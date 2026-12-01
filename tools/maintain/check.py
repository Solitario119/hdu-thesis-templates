"""检查指定学位类型的 Word 模板及其导出的示例 PDF。"""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import fitz

ROOT = Path(__file__).resolve().parents[2]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PROFILES = json.loads((ROOT / "docs/format-rules.json").read_text(encoding="utf-8"))["profiles"]


def degree_header(profile):
    return "杭州电子科技大学" + ("硕士" if profile.startswith("master-") else "博士") + "学位论文"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_word(profile):
    with ZipFile(ROOT / PROFILES[profile]) as package:
        require(package.testzip() is None, "Word 文件包损坏")
        doc = ET.fromstring(package.read("word/document.xml"))
        text = "".join(n.text or "" for n in doc.iter(W+"t"))
        professional = profile.endswith("-professional")
        require(("专业领域" in text) == professional and ("专业学位类别" in text) == professional, "封面类型及字段")
        require(degree_header(profile) in text, "中文扉页的学位层次")
        level = "Master" if profile.startswith("master-") else "Doctor"
        require("Degree of " + level in text, "英文扉页的学位层次")
        styles = ET.fromstring(package.read("word/styles.xml"))
        by_name = {s.find(W+"name").get(W+"val"): s for s in styles.findall(W+"style")}
        sects = doc.findall(".//"+W+"sectPr")
        require(len(sects) == 6, "Word 分节数量")
        for s in sects[:4]:
            require(s.find(W+"headerReference") is None and s.find(W+"footerReference") is None,
                    "前四节出现页眉或页脚")
        for s in sects[4:]:
            require(s.find(W+"pgMar").get(W+"header") == "1134", "Word 页眉距边界")
        require(sects[4].find(W+"pgNumType").get(W+"fmt") == "upperRoman", "Word 罗马页码")
        for name, halfpoints in [("论文正文",24),("heading 1",32),("heading 2",28),
                                  ("heading 3",24),("论文题注",21),("英文摘要标题",32),
                                  ("toc 1",24),("toc 2",24),("toc 3",24)]:
            require(by_name[name].find(W+"rPr/"+W+"sz").get(W+"val") == str(halfpoints), name+"字号")
        spacing = by_name["论文正文"].find(W+"pPr/"+W+"spacing")
        require(spacing.get(W+"line") == "400" and spacing.get(W+"lineRule") == "exact","Word 正文固定行距")
        fields = " ".join(e.text or "" for e in doc.iter(W+"instrText"))
        for code in ["TOC", "REF MethodsChapter", "SEQ", "REF HDU201", "SEQ HDUReference"]:
            require(code in fields, "Word 域缺失 " + code)
    print("通过：Word 分节、页码设置、样式、正文行距和交叉引用域。")


def compact(text):
    return re.sub(r"\s+", "", text)


def check_pdf(path, profile):
    with fitz.open(ROOT / "latex/frontmatter" / (profile + ".pdf")) as front, fitz.open(path) as pdf:
        require(len(front) == 4 and len(pdf) > 7, "前置页和正文页数")
        for i in range(4):
            page, sample = pdf[i], front[i]
            require(abs(page.rect.width - sample.rect.width) < 1 and
                    abs(page.rect.height - sample.rect.height) < 1, f"第 {i+1} 页纸型")
            require(compact(page.get_text(sort=True)) == compact(sample.get_text(sort=True)),
                    f"第 {i+1} 页的样张文字或顺序不同")
        numbers = []
        body_fonts = set()
        for i in range(4,len(pdf)):
            page = pdf[i]
            spans = [s for b in page.get_text("dict")["blocks"] if "lines" in b
                     for line in b["lines"] for s in line["spans"] if s["text"].strip()]
            require(abs(page.rect.width - 595.28) < 1 and abs(page.rect.height - 841.89) < 1, f"第 {i+1} 页纸型")
            if i >= 7:
                for span in spans:
                    if 82 < span["bbox"][1] < 750:
                        body_fonts.add((span["font"], round(span["size"], 1)))
            require(any(compact(s["text"]) == degree_header(profile) and s["bbox"][1] < 85 and
                        abs(s["size"]-10.5) < .15 for s in spans), f"第 {i+1} 页页眉")
            footer = "".join(s["text"].strip() for s in spans if s["bbox"][1] > 750)
            numbers.append(footer)
        for font, size in [("SimSun",12), ("TimesNewRoman",12), ("SimHei",16),
                           ("SimHei",14), ("SimHei",12), ("SimSun",10.5)]:
            require(any(font in name and pts == size for name, pts in body_fonts),
                    f"正文未检出所需字体字号 {font} {size}")
        first = numbers.index("1")
        require(numbers[:first] == ["I","II","III"], "示例摘要和目录页码")
        require(numbers[first:] == [str(n) for n in range(1,len(numbers)-first+1)], "正文页码连续性")
        require(len(pdf[6].get_links()) >= 8 and len(pdf.get_toc()) >= 8, "目录链接与书签")
        contents = compact("".join(p.get_text() for p in pdf[7:])).replace("（","(").replace("）",")")
        require("Error:" not in contents and "错误!" not in contents,"交叉引用域错误")
        for item in ["图2.1","表2.1","(2.1)","表A.1","参考文献"]:
            require(item in contents, "示例缺少 "+item)
        for i,title in [(4,"摘要"),(5,"ABSTRACT"),(6,"目录")]:
            spans = [s for b in pdf[i].get_text("dict")["blocks"] if "lines" in b
                     for l in b["lines"] for s in l["spans"]]
            require(any(compact(s["text"]) == title and abs(s["size"]-16)<.15 for s in spans),title+"字号")
        print(f"通过：PDF {len(pdf)} 页，前四页纸型及样张文字，页码、标题字号、目录链接和编号正常。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="本项目示例的定稿 PDF")
    parser.add_argument("--profile", choices=PROFILES, default="doctor-academic")
    args = parser.parse_args()
    check_word(args.profile)
    if args.pdf:
        check_pdf(args.pdf, args.profile)
