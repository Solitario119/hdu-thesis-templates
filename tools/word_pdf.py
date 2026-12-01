"""使用填写后的四页样张和 Word 导出的整篇论文生成定稿 PDF。"""
import argparse
import re
from pathlib import Path

import fitz

from build import copy_front


def compact(text):
    return re.sub(r"\s+", "", text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manuscript", type=Path, help="Word 导出的整篇论文 PDF")
    parser.add_argument("front", type=Path, help="填写后的四张前置页 PDF")
    parser.add_argument("output", type=Path, help="新生成的定稿 PDF")
    args = parser.parse_args()
    with fitz.open(args.manuscript) as manuscript, fitz.open(args.front) as front:
        if len(front) != 4 or len(manuscript) < 5:
            parser.error("检查封面、两张扉页、声明及摘要的分页。")
        if "摘要" not in compact(manuscript[4].get_text()):
            parser.error("第 5 页应为中文摘要。请先检查 Word 导出时的字体与分页。")
        for i in range(3):
            if compact(manuscript[i].get_text(sort=True)) != compact(front[i].get_text(sort=True)):
                parser.error(f"第 {i+1} 页文字不同，请核对两份材料中的身份信息、题目和日期。")
    copy_front(args.front, args.manuscript, args.output)
    print(args.output.resolve())
