# LaTeX 模板

使用 TeX Live 中的 XeLaTeX、latexmk、BibTeX 和 gbt7714。编译前请安装宋体（SimSun）、黑体（SimHei）和 Times New Roman。字体名称在 [fonts.tex](fonts.tex) 中设置。

在 [profile.tex](profile.tex) 选择学位类型，并填写 PDF 属性中的论文题目和作者。默认使用学术博士封面。

| 学位 | 学术学位 | 专业学位 |
| --- | --- | --- |
| 硕士 | `master-academic` | `master-professional` |
| 博士 | `doctor-academic` | `doctor-professional` |

在本目录运行 `latexmk -xelatex main.tex`，生成 `main.pdf`。在 [chapters/](chapters) 写摘要、正文和附录，在 [main.tex](main.tex) 调整章节顺序，在 [references.bib](references.bib) 添加文献。

## 替换封面、扉页和声明

填写同类型 [Word 模板](../word) 的前四页。导出整篇 PDF，提取文件开头的四页，用它替换 `frontmatter/<学位配置>.pdf`。例如专业硕士替换 `frontmatter/master-professional.pdf`。保留封面、中文扉页、英文扉页、声明的顺序。

也可以填写[官方封面](../official/附件33-学位论文封面.docx)，将两页导出为 `cover.pdf`，把对应 Word 模板的两张扉页和声明导出为 `titles.pdf`。下列命令从仓库根目录运行，以专业硕士为例。学术学位选第 1 页，专业学位选第 2 页。

```sh
python -m pip install -r tools/requirements.txt
python tools/front.py cover.pdf titles.pdf latex/frontmatter/master-professional.pdf --cover-page 2
```

在仓库根目录运行 `python tools/build.py`，输出为 `latex/thesis.pdf`，前四页保留原 PDF 坐标。
