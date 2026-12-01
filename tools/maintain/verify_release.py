"""检查仓库入口、四种 Word 配置、前置页和两份发布预览。"""
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote
from zipfile import ZipFile

import fitz
from lxml import etree as ET

from check import PROFILES, ROOT, check_pdf, check_word, compact, require
from word_variants import cover_for, generate, parts, save


def check_links():
    for source in ROOT.rglob("*.md"):
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", source.read_text(encoding="utf-8")):
            if "://" in target or target.startswith("mailto:"):
                continue
            path, _, anchor = unquote(target).partition("#")
            resolved = source.parent / path if path else source
            require(resolved.exists(), f"{source.name} 中的路径不存在 {target}")
            if anchor and resolved.suffix == ".md":
                headings = re.findall(r"^#+ (.+)$", resolved.read_text(encoding="utf-8"), re.M)
                anchors = {re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-") for heading in headings}
                require(anchor.lower() in anchors, f"{source.name} 中的章节链接不存在 {target}")


def content(archive, name):
    data = archive.read(name)
    if name.endswith((".xml", ".rels")):
        return ET.tostring(ET.fromstring(data), method="c14n")
    return data


def same_document(actual, expected):
    with ZipFile(actual) as a, ZipFile(expected) as b:
        names = {n for n in a.namelist() if not n.endswith("/")}
        require(names == {n for n in b.namelist() if not n.endswith("/")}, f"{actual.name} 打包部件不同")
        for name in names:
            require(content(a, name) == content(b, name), f"{actual.name} 待重新生成，部件 {name}")


def check_front(profile):
    with fitz.open(ROOT / "latex/frontmatter" / (profile + ".pdf")) as pdf:
        require(len(pdf) == 4, profile + " 前置页数量")
        pages = [compact(p.get_text()) for p in pdf]
        degree = "硕士" if profile.startswith("master-") else "博士"
        kind = "专业学位" if profile.endswith("-professional") else "学术学位"
        require(degree+"学位论文" in pages[0] and kind in pages[0], profile + " 封面")
        require("完成时间" in pages[0] and degree+"学位论文" in pages[1], profile + " 扉页")
        require(("Master" if degree == "硕士" else "Doctor") in pages[2], profile + " 英文扉页")
        require("原创性声明" in pages[3], profile + " 声明页")


def main():
    check_links()
    official = parts(ROOT / "official/附件33-学位论文封面.docx")
    master = parts(ROOT / PROFILES["doctor-academic"])
    with TemporaryDirectory() as tmp:
        for profile, filename in PROFILES.items():
            check_word(profile)
            check_front(profile)
            if profile != "doctor-academic":
                actual = Path(tmp) / Path(filename).name
                save(generate(master, cover_for(official, profile), profile), actual)
                same_document(actual, ROOT / filename)
    for software in ("Word", "LaTeX"):
        check_pdf(ROOT / "docs/previews" / f"学术博士-{software}.pdf", "doctor-academic")
    print("通过：本地链接、四种模板与前置页、变体再生成、Word 和 LaTeX 发布预览。")


if __name__ == "__main__":
    main()
