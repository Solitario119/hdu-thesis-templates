"""由同一份学术博士正文与各自的单页封面生成其他三种 Word 模板。"""
import argparse
import json
import posixpath
from copy import deepcopy
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as ET

ROOT = Path(__file__).resolve().parents[2]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PROFILES = json.loads((ROOT / "docs/format-rules.json").read_text(encoding="utf-8"))["profiles"]


def parts(path):
    with ZipFile(path) as source:
        return {key: source.read(key) for key in source.namelist() if not key.endswith("/")}


def xml(element):
    return ET.tostring(element, encoding="UTF-8", xml_declaration=True, standalone=True)


def illustrations(package):
    rels = ET.fromstring(package["word/_rels/document.xml.rels"])
    return {rel.get("Id"): package[posixpath.normpath(posixpath.join("word", rel.get("Target")))]
            for rel in rels if rel.get("Type").endswith("/image")}


def set_default(node, properties, tag, style_id):
    props = node.find(W + properties)
    if props is None:
        props = ET.Element(W + properties)
        node.insert(0, props)
    if props.find(W + tag) is None:
        style = ET.Element(W + tag, {W+"val": style_id})
        props.insert(0, style)


def selected_cover(cover, template):
    source_images = illustrations(cover)
    targets = {data: rid for rid, data in illustrations(template).items()}
    defaults = {s.get(W+"type"): "Cover" + s.get(W+"styleId")
                for s in ET.fromstring(cover["word/styles.xml"]).findall(W+"style")
                if s.get(W+"default") == "1"}
    available = {s.get(W+"styleId") for s in ET.fromstring(template["word/styles.xml"]).findall(W+"style")}
    body = ET.fromstring(cover["word/document.xml"]).find(W+"body")
    for element in body:
        if element.tag == W+"sectPr":
            continue
        item = deepcopy(element)
        for node in item.iter():
            if node.tag in {W+"pStyle", W+"rStyle", W+"tblStyle"}:
                style = "Cover" + node.get(W+"val")
                if style not in available:
                    raise ValueError(f"整篇模板缺少样张样式 {style}")
                node.set(W+"val", style)
            for attr, rid in list(node.attrib.items()):
                if attr.startswith(R):
                    node.set(attr, targets[source_images[rid]])
        for para in item.iter(W+"p"):
            set_default(para, "pPr", "pStyle", defaults["paragraph"])
        for table in item.iter(W+"tbl"):
            set_default(table, "tblPr", "tblStyle", defaults["table"])
        yield item


def form_text(element):
    return "".join(node.text or "" for node in element.iter(W+"t"))


def professional_spacing(fields, info_table):
    # Preserve the measured single-page layout when the second official form is used alone.
    spacer = fields[1].find(".//"+W+"spacing")
    spacer.set(W+"line", "20")
    spacer.set(W+"lineRule", "exact")
    heading = fields[2].find(".//"+W+"spacing")
    heading.attrib.pop(W+"beforeLines", None)
    heading.set(W+"before", "20")
    heading.set(W+"after", "160")
    for height in info_table.iter(W+"trHeight"):
        height.set(W+"val", "635")
        height.set(W+"hRule", "atLeast")


def keep_title_label_together(title_table):
    # The official first cell fits the label when its side padding is reduced.
    cell = title_table.find(".//"+W+"tcPr")
    margins = ET.SubElement(cell, W+"tcMar")
    for side in ("left", "right"):
        ET.SubElement(margins, W+side, {W+"w": "32", W+"type": "dxa"})


def cover_for(official, profile):
    package = official.copy()
    root = ET.fromstring(package["word/document.xml"])
    body = root.find(W+"body")
    children = list(body)
    starts = [i for i,n in enumerate(children) if n.tag == W+"tbl" and "学校代码" in form_text(n)]
    ends = [i for i,n in enumerate(children) if n.tag == W+"tbl" and "完成时间" in form_text(n)]
    if len(starts) != 2 or len(ends) != 2 or not starts[0] < ends[0] < starts[1] < ends[1]:
        raise ValueError("请按所用批次的附件 33 核对两页封面的表格结构。")
    professional = profile.endswith("-professional")
    selection = children[starts[int(professional)]:ends[int(professional)]+1]
    for node in children:
        if node not in selection and node.tag != W+"sectPr":
            body.remove(node)
    for node in list(body.iter()):
        if ET.QName(node).localname in {"AlternateContent", "drawing", "pict"} and "阅后删除" in form_text(node):
            node.getparent().remove(node)
    for node in body.iter(W+"t"):
        if node.text:
            node.text = node.text.replace("硕/博", "硕" if profile.startswith("master-") else "博")
    title_table = next(n for n in selection if n.tag == W+"tbl" and "论文题目" in form_text(n))
    keep_title_label_together(title_table)
    if professional:
        professional_spacing(selection, selection[-1])
    package["word/document.xml"] = xml(root)
    return package


def generate(template, cover, profile):
    package = template.copy()
    root = ET.fromstring(package["word/document.xml"])
    body = root.find(W+"body")
    boundary = next(i for i,node in enumerate(body) if node.find(".//"+W+"sectPr") is not None)
    for node in list(body)[:boundary]:
        body.remove(node)
    for i, node in enumerate(selected_cover(cover, template)):
        body.insert(i, node)
    if profile.startswith("master-"):
        for node in body.iter(W+"t"):
            if node.text:
                node.text = (node.text.replace("杭州电子科技大学博士学位论文", "杭州电子科技大学硕士学位论文")
                             .replace("Degree of Doctor", "Degree of Master")
                             .replace("800 至 1000 字", "约 500 字"))
        core = "docProps/core.xml"
        package[core] = package[core].replace("工科博士学位论文".encode(), "工科硕士学位论文".encode())
        for name in package:
            if name.startswith("word/header") and name.endswith(".xml"):
                package[name] = package[name].replace("博士学位论文".encode(), "硕士学位论文".encode())
    package["word/document.xml"] = xml(root)
    return package


def save(package, destination):
    with NamedTemporaryFile(dir=destination.parent, delete=False, suffix=".docx") as file:
        temp = Path(file.name)
    try:
        with ZipFile(temp, "w", ZIP_DEFLATED) as result:
            for name, contents in package.items():
                result.writestr(name, contents)
        temp.replace(destination)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="生成文件的输出目录")
    parser.add_argument("--covers-only", action="store_true", help="仅生成四份单页可编辑封面")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    original = parts(ROOT / "official/附件33-学位论文封面.docx")
    master = parts(ROOT / PROFILES["doctor-academic"])
    for profile, filename in PROFILES.items():
        name = Path(filename)
        if args.covers_only:
            save(cover_for(original, profile), args.output_dir / (name.stem + "-封面.docx"))
        elif profile != "doctor-academic":
            save(generate(master, cover_for(original, profile), profile), args.output_dir / name.name)
