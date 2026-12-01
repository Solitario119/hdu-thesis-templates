"""编译 LaTeX 论文，按原 PDF 坐标保留封面、扉页和声明。"""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import subprocess

from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject

ROOT = Path(__file__).resolve().parents[1]
LATEX = ROOT / "latex"


def copy_front(source, compiled, output):
    """Preserve destination page references, links and outlines in the compiled PDF."""
    if output.resolve() in (source.resolve(), compiled.resolve()):
        raise ValueError("请选择新的输出路径。")
    front = PdfReader(source)
    writer = PdfWriter(clone_from=compiled)
    if len(front.pages) != 4 or len(writer.pages) <= 4:
        raise ValueError("前置页应含封面、中文扉页、英文扉页和声明共 4 页，论文还须包含正文。")
    for page, original in zip(writer.pages[:4], front.pages):
        for key in ("/Contents", "/Resources", "/MediaBox", "/CropBox", "/Rotate", "/Group",
                    "/BleedBox", "/TrimBox", "/ArtBox", "/UserUnit"):
            name = NameObject(key)
            if name in original:
                page[name] = original.raw_get(name).clone(writer)
            elif name in page:
                del page[name]
    with NamedTemporaryFile(dir=output.parent, delete=False, suffix=".pdf") as tmp:
        temp = Path(tmp.name)
    try:
        writer.write(temp)
        temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)


def front_from_recorder(work):
    forms = (LATEX / "frontmatter").resolve()
    profiles = {"doctor-academic", "doctor-professional", "master-academic", "master-professional"}
    files = (Path(work) / "main.fls").read_text(encoding="utf-8", errors="replace").splitlines()
    selected = set()
    for line in files:
        if line.startswith("INPUT "):
            path = (LATEX / line[6:]).resolve()
            if path.suffix == ".pdf" and path.parent == forms and path.stem in profiles:
                selected.add(path)
    if len(selected) != 1:
        raise ValueError("请核对 profile.tex 及对应的四页前置 PDF。")
    return selected.pop()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=LATEX / "thesis.pdf")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="hdu-thesis-") as work:
        subprocess.run(["latexmk", "-xelatex", "-recorder", "-interaction=nonstopmode", "-halt-on-error",
                        "-outdir=" + Path(work).as_posix(), "main.tex"], cwd=LATEX, check=True)
        copy_front(front_from_recorder(work), Path(work) / "main.pdf", args.output.resolve())
    print(args.output.resolve())
