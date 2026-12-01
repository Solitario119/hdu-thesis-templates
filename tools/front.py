"""将 Word 导出的封面、中英文扉页和声明合并为四页 PDF。"""
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile
from pypdf import PdfReader, PdfWriter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cover", type=Path)
    parser.add_argument("titles", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cover-page", type=int, choices=[1, 2],
                        help="填写两页官方封面后选择 1 学术学位或 2 专业学位")
    args = parser.parse_args()
    if args.output.resolve() in {args.cover.resolve(), args.titles.resolve()}:
        parser.error("输出文件应与输入文件分开。")
    writer = PdfWriter()
    for path, count in [(args.cover, 1), (args.titles, 3)]:
        source = PdfReader(path)
        pages = source.pages
        if path == args.cover and args.cover_page is not None:
            if len(pages) != 2:
                parser.error("--cover-page 用于从两页官方封面中选取一页。")
            pages = [pages[args.cover_page - 1]]
        if len(pages) != count:
            parser.error(f"{path} 应为 {count} 页，实际为 {len(source.pages)} 页")
        for page in pages:
            width, height = float(page.mediabox.width), float(page.mediabox.height)
            if abs(width - 595.28) > 1 or abs(height - 841.89) > 1:
                parser.error(f"{path} 含非 A4 纵向页面")
            writer.add_page(page)
    with NamedTemporaryFile(dir=args.output.parent, delete=False, suffix=".pdf") as tmp:
        result = Path(tmp.name)
    try:
        writer.write(result)
        result.replace(args.output)
    finally:
        result.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
