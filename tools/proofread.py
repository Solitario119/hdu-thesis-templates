"""逐页查找需要复核的排版位置。python tools/proofread.py thesis.pdf [--json report.json]"""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import fitz

FIELD = re.compile(r"错误[!！]?\s*(?:未找到引用源|未定义书签)|Error!\s*(?:Reference source not found|Bookmark not defined)", re.I)
MISSING = re.compile(r"(?:图|表|式|第)\s*[（(]?\s*\?{2}|\[\s*\?{1,2}\s*\]")
OBJECT = re.compile(r"(图|表)([ \u3000\u00a0]*)([A-Z\d]+\.\d+)(?!\d)")
CAPTION = re.compile(r"^\s*(续表|图|表)\s*[A-Z\d]+\.\d+(?:\s|　|[\u4e00-\u9fff])")
BODY_START = re.compile(r"^(?:第[一二三四五六七八九十\d]+章|1(?:[.、]?\s+|\s*(?:绪论|引言)))")
PAGE_TITLE = re.compile(r"^(?:第[一二三四五六七八九十\d]+章|\d+\s+\D|摘要$|ABSTRACT$|目录$|致谢$|参考文献$|附录|作者在读期间)")
NUMBER = re.compile(r"^(?:\d+|[IVXLCDM]+|[Ⅰ-Ⅻ]+)$")

def layout(page):
    box = page.rect
    rows = []
    folio = ""
    for block in page.get_text("dict", flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"]:
        for line in block.get("lines", []):
            value = "".join(s["text"] for s in line["spans"]).strip()
            if not value:
                continue
            rect = fitz.Rect(line["bbox"])
            if rect.y0 > box.height * .90 and NUMBER.fullmatch(value) and abs((rect.x0+rect.x1)/2 - box.width/2) < box.width * .09:
                folio = value
            elif box.height * .095 <= rect.y0 < box.height * .92:
                rows.append((rect, value, max(s["size"] for s in line["spans"])))
    rows.sort(key=lambda row: (round(row[0].y0), row[0].x0))
    ink = [r for r, _, _ in rows]
    graphics = []
    for kind, coords in page.get_bboxlog():
        r = fitz.Rect(coords)
        if kind not in {"fill-image", "stroke-path", "fill-path", "fill-shade"}:
            continue
        if r.width < 2 or r.y1 < box.height * .095 or r.y0 > box.height * .92:
            continue
        if r.width >= box.width * .98 and r.height >= box.height * .98:
            continue
        ink.append(r)
        graphics.append(r)
    return rows, ink, graphics, folio

def starts_chapter(rows):
    if not rows:
        return False
    top = rows[0][0].y0
    title = " ".join(text for box, text, size in rows[:4] if size >= 14 and abs(box.y0 - top) < 3)
    return bool(PAGE_TITLE.match(title.replace("　", " ").strip()))


def bibliography_entries(layouts, start):
    """Read numbered entries across wrapped lines and page breaks."""
    active = False
    entry = None
    for i in range(start, len(layouts)):
        rows = layouts[i][0]
        for _, value, size in rows:
            title = "".join(value.split())
            if title == "参考文献" and size >= 14:
                active = True
                continue
            if not active:
                continue
            if size >= 14 and (title.startswith(("附录", "作者在读期间", "致谢"))):
                if entry:
                    yield entry
                return
            label = re.match(r"^[\[［]\s*(\d+)\s*[\]］]", value)
            if label:
                if entry:
                    yield entry
                entry = (i, label[1], [])
            if entry:
                entry[2].append(value)
    if entry:
        yield entry


def reference_findings(layouts, start):
    groups = defaultdict(dict)
    for page, number, lines in bibliography_entries(layouts, start):
        text = "".join("".join(lines).split())
        kind = re.search(r"[\[［]([JC])[\]］]", text, re.I)
        if not kind:
            continue
        # DOI resolvers count as DOI display. A separate publisher URL counts as a URL.
        doi = bool(re.search(r"10\.\d{4,9}/\S+", text, re.I))
        urls = re.findall(r"https?://([^/\s]+?)(?:/|$)", text, re.I)
        other_url = any(host.lower() not in {"doi.org", "dx.doi.org"} for host in urls)
        for feature, present in (("DOI", doi), ("URL", other_url)):
            group = groups[kind[1].upper(), feature]
            group.setdefault(present, (page, number))
    for (kind, feature), samples in groups.items():
        if len(samples) == 2:
            yes, no = samples[True], samples[False]
            yield yes[0], (f"[{kind}] 条目 [{yes[1]}] 显示 {feature}，"
                           f"[{no[1]}]（PDF 第 {no[0]+1} 页）未显示。核对载体及正文采用的著录方式。")


def inspect(pdf, first_page=None):
    report, variants = [], defaultdict(dict)
    layouts = [layout(page) for page in pdf]
    if first_page:
        start = first_page-1
    else:
        start = next((i for i,(rows,_,_,num) in enumerate(layouts)
                      if num == "1" or any(size >= 14 and BODY_START.match(s) for _,s,size in rows)), None)
    def add(code, i, evidence):
        report.append({"id":code, "pdf_page":i+1, "printed_page":layouts[i][3] or None, "evidence":evidence})
    for i, (rows, ink, graphics, folio) in enumerate(layouts):
        h = pdf[i].rect.height
        for _, s, _ in rows:
            if FIELD.search(s) or MISSING.search(s):
                add("R1", i, s[:120])
            if "\ufffd" in s:
                add("R2", i, s[:120])
        if start is None or i < start:
            continue
        if not ink:
            add("P1", i, "版心内未检出正文文字或图形；对照双页预览。")
            continue
        for rect,s,size in rows:
            cap = CAPTION.match(s)
            if cap and abs((rect.x0 + rect.x1)/2 - pdf[i].rect.width/2) < pdf[i].rect.width*.07:
                if cap[1] in ("表","续表") and rect.y0 > h*.73:
                    if not any(r.y0 >= rect.y1-1 for r in ink if r is not rect):
                        add("T1",i,s[:90])
                if cap[1] == "图" and rect.y0 < h*.22 and not any(g.y0 < rect.y0 and g.y1 <= rect.y1 for g in graphics):
                    add("F1",i,s[:90])
                continue
            for match in OBJECT.finditer(s):
                spelling = "有空格" if match[2] else "无空格"
                variants[match[1]].setdefault(spelling,(i,match[0],s[:75]))
        bands = sorted((max(h*.095,r.y0), min(h*.92,r.y1)) for r in ink)
        end = bands[0][1]
        for y0,y1 in bands[1:]:
            if y0-end > h*.28:
                add("P2",i,f"页内两段内容相距约 {(y0-end)*25.4/72:.0f} mm。")
            end=max(end,y1)
        if end < h*.55 and i+1 < len(layouts):
            next_rows = layouts[i+1][0]
            if next_rows and not starts_chapter(next_rows):
                add("P3",i,"本页下半部空白，下一页起始处未识别出章题。")
    for group, forms in variants.items():
        if len(forms)>1:
            for style,(i,example,context) in forms.items():
                add("S1",i,f"{group}号{style}，检索样例 {example} ｜ {context}")
    if start is not None:
        for page, note in reference_findings(layouts, start):
            add("B1", page, note)
    report.sort(key=lambda hit:(hit["pdf_page"],hit["id"]))
    return {"pages":len(pdf),"body_from_pdf_page":None if start is None else start+1,"findings":report}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--body-from",type=int,metavar="N",help="正文首页在 PDF 中的物理页序，从 1 开始")
    parser.add_argument("--json",type=Path,help="保存 UTF-8 检查结果")
    args=parser.parse_args()
    if args.json and args.json.resolve()==args.pdf.resolve():
        parser.error("报告与论文 PDF 需要使用不同路径。")
    with fitz.open(args.pdf) as pdf:
        if args.body_from is not None and not 1<=args.body_from<=len(pdf):
            parser.error("--body-from 超出 PDF 页数。")
        result=inspect(pdf,args.body_from)
    if args.json:
        args.json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    start=result["body_from_pdf_page"]
    print(f"共 {result['pages']} 页，{len(result['findings'])} 个复核位置。")
    if start is None:
        print("未识别正文首页。可用 --body-from N 开启版面检查。")
    else:
        print(f"版面检查从 PDF 第 {start} 页开始。")
    for issue in result["findings"]:
        print(f"PDF {issue['pdf_page']:>3}  {issue['id']}  {issue['evidence']}")

if __name__=="__main__":
    main()
