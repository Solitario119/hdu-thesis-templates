\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{hdu-thesis}[2026/12/01 HDU engineering graduate thesis]
\LoadClass[UTF8,a4paper,twoside,openany,fontset=none,zihao=-4,scheme=plain]{ctexbook}
\RequirePackage{iftex}
\RequireXeTeX
\RequirePackage[left=30mm,right=30mm,top=30mm,bottom=30mm,headheight=13bp,headsep=4.8mm,footskip=12.5mm]{geometry}
\input{fonts.tex}
\RequirePackage{graphicx,pdfpages,amsmath,booktabs,longtable,caption,fancyhdr}
\RequirePackage{array}
\RequirePackage[titles]{tocloft}
\RequirePackage[super,square,sort&compress]{natbib}
\RequirePackage[unicode,hidelinks]{hyperref}
\RequirePackage{etoolbox}
\newcommand{\thesisprofile}[1]{%
  \ifboolexpr{test {\ifstrequal{#1}{master-academic}} or test {\ifstrequal{#1}{master-professional}}}
    {\def\thesisdegree{硕士}\def\abstractlength{约 500 字}}
    {\ifboolexpr{test {\ifstrequal{#1}{doctor-academic}} or test {\ifstrequal{#1}{doctor-professional}}}
       {\def\thesisdegree{博士}\def\abstractlength{800 至 1000 字}}
       {\ClassError{hdu-thesis}{Unknown thesis profile '#1'}{See profile.tex for the four supported values.}}}%
  \def\thesisfront{frontmatter/#1.pdf}}
\renewcommand\normalsize{\@setfontsize\normalsize{12bp}{20bp}%
  \abovedisplayskip=10bp plus 2bp minus 2bp\belowdisplayskip=\abovedisplayskip
  \abovedisplayshortskip=4bp\belowdisplayshortskip=7bp}
\normalsize
\setlength{\parindent}{2em}
\setlength{\parskip}{0pt}
\setlength{\bibsep}{0pt}
\AtBeginEnvironment{thebibliography}{\raggedright}
\setlength{\intextsep}{6bp plus 2bp minus 1bp}
\setlength{\floatsep}{6bp plus 2bp minus 1bp}
\raggedbottom
\newcommand{\chapterfont}{\normalfont\headinghei\headinglatin\fontsize{16bp}{32bp}\selectfont}
\ctexset{chapter={name={,},number=\arabic{chapter},format=\centering\chapterfont,nameformat={},numberformat={},titleformat={},
  % Word includes the bottom space of the double-spaced title line before the paragraph skip.
  aftertitle=\rule[-24bp]{0pt}{24bp},aftername=\hspace{1em},afterindent=true,beforeskip=40bp,afterskip=20bp,fixskip=true},
  section={format=\raggedright\headinghei\headinglatin\fontsize{14bp}{20bp}\selectfont,
  afterindent=true,beforeskip=14bp,afterskip=7bp},subsection={format=\raggedright\headinghei\headinglatin\fontsize{12bp}{20bp}\selectfont,
  afterindent=true,beforeskip=12bp,afterskip=6bp},subsubsection={format=\raggedright\bfseries\headinghei\fontsize{12bp}{20bp}\selectfont}}
\setcounter{secnumdepth}{3}
\setcounter{tocdepth}{2}
\renewcommand{\contentsname}{目录}
\renewcommand{\bibname}{参考文献}
\renewcommand{\figurename}{图}
\renewcommand{\tablename}{表}
\renewcommand{\cftchapfont}{\normalfont}
\renewcommand{\cftchappagefont}{\normalfont}
\renewcommand{\cftchapleader}{\cftdotfill{\cftdotsep}}
\setlength{\cftbeforechapskip}{0pt}
\setlength{\cftchapnumwidth}{2.4em}
\renewcommand{\tableofcontents}{\chapter*{\contentsname}\@starttoc{toc}}
\newcommand{\thesisstyle}{\fancyhf{}\fancyhead[C]{\normalfont\fontsize{10.5bp}{13bp}\selectfont 杭州电子科技大学\thesisdegree 学位论文}%
  \fancyfoot[C]{\normalfont\fontsize{10.5bp}{13bp}\selectfont\thepage}%
  \renewcommand{\headrulewidth}{0pt}\renewcommand{\footrulewidth}{0pt}}
\pagestyle{fancy}\thesisstyle
\fancypagestyle{plain}{\thesisstyle}
% Match the Chinese equation references and use upright Arabic digits.
\def\tagform@#1{\maketag@@@{\normalfont（\ignorespaces#1\unskip）}}
\newcommand{\thesistablefont}{\normalfont\fontsize{10.5bp}{20bp}\selectfont}
\newcolumntype{Y}[1]{>{\centering\arraybackslash}p{\dimexpr\linewidth/#1-2\tabcolsep\relax}}
\DeclareCaptionFont{thesiscaption}{\normalfont\fontsize{10.5bp}{16bp}\selectfont}
\DeclareCaptionLabelFormat{hdu}{#1\kern0pt#2}
\captionsetup{labelformat=hdu,font=thesiscaption,labelsep=quad,justification=centering}
\captionsetup[table]{position=top}
\newcommand{\unnumbered}[1]{\chapter*{#1}\phantomsection\addcontentsline{toc}{chapter}{#1}}
\newcommand{\keywords}[2]{\par\vspace{20bp}\noindent #1\enspace #2\par}
\endinput
