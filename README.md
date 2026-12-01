# 杭州电子科技大学工科学位论文模板

本项目由杭电学生维护，适用于工科硕士、博士中文学位论文。封面和扉页沿用学校样张，正文按《杭州电子科技大学研究生学位论文格式统一要求》编排。提交要求以研究生院当批通知为准。

## Word

按学位下载一份，填写前四页，再替换摘要和正文。

| 学位 | 学术学位 | 专业学位 |
| --- | --- | --- |
| 硕士 | [杭电学术硕士论文模板.docx](word/杭电学术硕士论文模板.docx) | [杭电专业硕士论文模板.docx](word/杭电专业硕士论文模板.docx) |
| 博士 | [杭电学术博士论文模板.docx](word/杭电学术博士论文模板.docx) | [杭电专业博士论文模板.docx](word/杭电专业博士论文模板.docx) |

## LaTeX

在 [profile.tex](latex/profile.tex) 选学位类型，进入 `latex/` 运行 `latexmk -xelatex main.tex`。[字体、封面与编译说明](latex/README.md)

[Word 预览](docs/previews/学术博士-Word.pdf) · [LaTeX 预览](docs/previews/学术博士-LaTeX.pdf) · [排版指南](docs/排版指南.md) · [定稿检查](docs/定稿检查.md)

项目代码、原创样式和文档采用 [MIT 许可](LICENSE)。学校样张保留原有权利，出处见[学校格式文件](official/README.md)。
