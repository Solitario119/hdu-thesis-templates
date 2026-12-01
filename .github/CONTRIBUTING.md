# 参与维护

报告排版问题时，请注明学位类型、软件版本和出错页码，可附局部截图。学校或学院更新要求时，请附通知链接、适用批次和条款。

- **Word**　四份模板共用正文。修改[学术博士模板](../word/杭电学术博士论文模板.docx)后，在仓库根目录运行 `python tools/maintain/word_variants.py word`，同步其余三份。
- **LaTeX**　版式在 [hdu-thesis.cls](../latex/hdu-thesis.cls)，字体在 [fonts.tex](../latex/fonts.tex)。改动版式后重新编译，并更新[学术博士预览](../docs/previews)。
- **学校要求**　同步调整两套模板和[格式规则表](../docs/format-rules.json)。学院的补充规定请标明适用范围。

以下命令在仓库根目录运行，使用 Python 3.10 或更高版本。

```sh
python -m pip install -r tools/requirements.txt
python tools/maintain/verify_release.py
```

更新 Word 预览时，可用 `python tools/word_pdf.py manuscript.pdf front.pdf output.pdf` 将单独导出的四页并入整篇 PDF。输出中的声明取自 `front.pdf` 的第 4 页。

GitHub Actions 还会用 TeX Live 自带的字体试编四种学位配置。发布预览使用模板指定的宋体、黑体和 Times New Roman。
