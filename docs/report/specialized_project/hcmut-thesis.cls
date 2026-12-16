% =====================================================================
%  hcmut-thesis.cls -- HCMUT report class (Specialized Project template)
%  Based on https://github.com/hoang-himself/hcmut-thesis (LPPL 1.3c)
%
%  Class options:
%    english     (default) English labels on cover page and headings
%    vietnamese  Vietnamese labels (Mục lục, Chương, Tài liệu tham khảo...)
%    draft/final and any other option is passed on to memoir
% =====================================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{hcmut-thesis}[2026/11/09 HCMUT Specialized Project template]

\newif\if@vietnamese
\@vietnamesefalse
\DeclareOption{vietnamese}{\@vietnamesetrue}
\DeclareOption{english}{\@vietnamesefalse}
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{memoir}}
\ProcessOptions\relax
\LoadClass[12pt,a4paper,oneside]{memoir}

\RequirePackage[utf8]{vntex,inputenc}
\RequirePackage{anyfontsize,mathptmx}
\RequirePackage[T5]{fontenc}

\RequirePackage{geometry,graphicx,indentfirst,setspace}
\RequirePackage{tikz}
\RequirePackage[center]{caption}
\RequirePackage{lastpage,longtable,array,xcolor}

\RequirePackage{fancyhdr,hyperref}
\RequirePackage[super,square,sort]{natbib}

\if@vietnamese
  \RequirePackage[vietnamese]{babel}
\else
  \RequirePackage[english]{babel}
\fi

% ---------------------------------------------------------------------
%  Language-dependent labels
% ---------------------------------------------------------------------
\newcommand{\MonthEN}{%
  \ifcase \the\month
  \or January\or February\or March\or April\or May\or June
  \or July\or August\or September\or October\or November\or December
  \fi}

\if@vietnamese
  \newcommand{\@upperuniname}{Đại học Quốc gia Thành phố Hồ Chí Minh}
  \newcommand{\@uniname}{Trường Đại học Bách khoa}
  \newcommand{\@deptname}{Khoa Khoa học và Kỹ thuật Máy tính}
  \newcommand{\@reporttype}{Đồ án chuyên ngành}
  \newcommand{\@stumajor}{Khoa học Máy tính}
  \newcommand{\@reportplace}{TP. Hồ Chí Minh}
  \newcommand{\@reporttime}{tháng \the\month/\the\year}
  \newcommand{\@majorlabel}{Ngành}
  \newcommand{\@supervisorlabel}{Giảng viên hướng dẫn}
  \newcommand{\@studentlabel}{Sinh viên thực hiện}
  \newcommand{\@committeelabel}{Hội đồng}
  \newcommand{\@reviewerlabel}{Giảng viên phản biện}
  \newcommand{\@bibtitle}{Tài liệu tham khảo}
  \addto\captionsvietnamese{%
    \renewcommand{\contentsname}{Mục lục}%
    \renewcommand{\listtablename}{Danh mục bảng biểu}%
    \renewcommand{\listfigurename}{Danh mục hình ảnh}%
    \renewcommand{\tablename}{Bảng}%
    \renewcommand{\figurename}{Hình}%
    \renewcommand{\chaptername}{Chương}%
    \renewcommand{\appendixname}{Phụ lục}%
    \renewcommand{\bibname}{Tài liệu tham khảo}%
  }
  % Vietnamese names for \cref / \Cref (if cleveref is loaded in main.tex)
  \AtBeginDocument{%
    \@ifpackageloaded{cleveref}{%
      \crefname{chapter}{chương}{chương}\Crefname{chapter}{Chương}{Chương}%
      \crefname{section}{mục}{mục}\Crefname{section}{Mục}{Mục}%
      \crefname{subsection}{mục}{mục}\Crefname{subsection}{Mục}{Mục}%
      \crefname{appendix}{phụ lục}{phụ lục}\Crefname{appendix}{Phụ lục}{Phụ lục}%
      \crefname{figure}{hình}{hình}\Crefname{figure}{Hình}{Hình}%
      \crefname{table}{bảng}{bảng}\Crefname{table}{Bảng}{Bảng}%
      \crefname{equation}{phương trình}{phương trình}%
      \Crefname{equation}{Phương trình}{Phương trình}%
      \crefname{enumi}{mục}{mục}\Crefname{enumi}{Mục}{Mục}%
      \crefname{footnote}{chú thích}{chú thích}%
      \Crefname{footnote}{Chú thích}{Chú thích}%
      \def\crefpairconjunction{ và }%
      \def\crefmiddleconjunction{, }%
      \def\creflastconjunction{ và }%
      \def\crefrangeconjunction{ đến }%
    }{}%
  }
\else
  \newcommand{\@upperuniname}{Vietnam National University Ho Chi Minh City}
  \newcommand{\@uniname}{Ho Chi Minh City University of Technology}
  \newcommand{\@deptname}{Faculty of Computer Science and Engineering}
  \newcommand{\@reporttype}{Specialized Project}
  \newcommand{\@stumajor}{Computer Science}
  \newcommand{\@reportplace}{Ho Chi Minh City}
  \newcommand{\@reporttime}{\MonthEN\ \the\year}
  \newcommand{\@majorlabel}{Major}
  \newcommand{\@supervisorlabel}{Supervisor(s)}
  \newcommand{\@studentlabel}{Students}
  \newcommand{\@committeelabel}{Council}
  \newcommand{\@reviewerlabel}{Reviewer}
  \newcommand{\@bibtitle}{References}
\fi

% ---------------------------------------------------------------------
%  Setters used in main.tex
% ---------------------------------------------------------------------
\newcommand{\upperuniname}[1]{\renewcommand{\@upperuniname}{#1}}
\newcommand{\uniname}[1]{\renewcommand{\@uniname}{#1}}
\newcommand{\deptname}[1]{\renewcommand{\@deptname}{#1}}
\newcommand{\reporttype}[1]{\renewcommand{\@reporttype}{#1}}
\newcommand{\stumajor}[1]{\renewcommand{\@stumajor}{#1}}
\newcommand{\reportplace}[1]{\renewcommand{\@reportplace}{#1}}
\newcommand{\reporttime}[1]{\renewcommand{\@reporttime}{#1}}

\renewcommand{\@title}{Report title}

\newcommand{\@supervisor}{Supervisor}
\newcommand{\supervisor}[1]{\renewcommand{\@supervisor}{#1}}

% Optional fields: shown on the cover only when set
\newcommand{\@defcouncil}{}
\newcommand{\defcouncil}[1]{\renewcommand{\@defcouncil}{#1}}
\newcommand{\@reviewer}{}
\newcommand{\reviewer}[1]{\renewcommand{\@reviewer}{#1}}

\newcommand{\@stuname}{Student name -- xxxxxxx}
\newcommand{\stuname}[1]{\renewcommand{\@stuname}{#1}}

% ---------------------------------------------------------------------
%  Page layout
% ---------------------------------------------------------------------
\usetikzlibrary{calc}

\geometry{
  paper=a4paper,
  left=3cm,
  right=2cm,
  vmargin=2cm,
  includeheadfoot=true,
  headheight=30pt
}

\renewcommand{\large}{\fontsize{15}{15}\selectfont}
\renewcommand{\Large}{\fontsize{20}{20}\selectfont}

\OnehalfSpacing
\raggedbottom
\renewcommand{\arraystretch}{1.2}

% Numbering / table-of-contents depth
\setsecnumdepth{subsection}
\settocdepth{subsection}

\setlength{\cfttablenumwidth}{3em}
\setlength{\cftfigurenumwidth}{3em}

\AtBeginDocument{\renewcommand*\bibname{\@bibtitle}}

\hypersetup{
  colorlinks=true,
  linkcolor=black,
  citecolor=black,
  urlcolor=black
}

% Header / footer (theo mẫu khoa: logo + tên trường/khoa, chân trang có "Trang x/N")
\newcommand{\hcm@dots}{..........................................}
\setlength{\headheight}{40pt}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}

\newcommand{\hcm@header}{%
  \raisebox{-0.6ex}{\includegraphics[height=0.85cm]{graphics/hcmut.png}}\hspace{0.5em}%
  \begin{tabular}[c]{@{}l@{}}
    {\fontsize{8}{10}\selectfont\bfseries Trường Đại Học Bách Khoa - Đại học Quốc gia TP.HCM}\\[2pt]
    {\fontsize{8}{10}\selectfont\bfseries Khoa Khoa Học \& Kỹ Thuật Máy Tính}
  \end{tabular}}
\newcommand{\hcm@footleft}{\fontsize{8}{10}\selectfont Báo cáo Đồ án chuyên ngành - HK1 2026 - 2027}
% Phần mở đầu (số La Mã) chỉ ghi "Trang i"; phần chính ghi "Trang x/N"
\newcommand{\hcm@footright}{\fontsize{8}{10}\selectfont
  \if@mainmatter Trang \thepage/\pageref{LastPage}\else Trang \thepage\fi}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\hcm@header}
\fancyfoot[L]{\hcm@footleft}
\fancyfoot[R]{\hcm@footright}
% Trang mở đầu chương (kiểu plain của memoir) dùng cùng đầu/chân trang
\fancypagestyle{plain}{%
  \fancyhf{}%
  \fancyhead[L]{\hcm@header}%
  \fancyfoot[L]{\hcm@footleft}%
  \fancyfoot[R]{\hcm@footright}%
  \renewcommand{\headrulewidth}{0.4pt}%
  \renewcommand{\footrulewidth}{0pt}}

% Chú thích bảng/hình: "Bảng 1.1:" đậm, nội dung nghiêng
\captionsetup{labelfont=bf,textfont=it,labelsep=colon}

% ---------------------------------------------------------------------
%  Kiểu tiêu đề chương: "1   TÊN CHƯƠNG" in hoa, đậm, kẻ ngang bên dưới.
%  Chương không đánh số (mục lục, danh mục, tài liệu tham khảo): căn giữa, không kẻ.
% ---------------------------------------------------------------------
\newif\ifhcm@num
\newif\ifhcm@appx
\hcm@numfalse
\hcm@appxfalse
\let\hcm@oldappendix\appendix
\renewcommand{\appendix}{\hcm@oldappendix\hcm@appxtrue}

\makechapterstyle{hcmut}{%
  \setlength{\beforechapskip}{6pt}%
  \renewcommand*{\chaptitlefont}{\normalfont\fontsize{20}{24}\selectfont\bfseries}%
  \renewcommand*{\chapnumfont}{\normalfont\fontsize{20}{24}\selectfont\bfseries}%
  \renewcommand*{\printchaptername}{}%
  \renewcommand*{\chapternamenum}{}%
  \renewcommand*{\printchapternum}{%
    \hcm@numtrue\chapnumfont
    \ifhcm@appx\MakeUppercase{\appendixname}\ \fi
    \thechapter\hspace{0.9em}}%
  \renewcommand*{\afterchapternum}{}%
  \renewcommand*{\printchaptertitle}[1]{%
    \ifhcm@num
      \chaptitlefont\MakeUppercase{##1}%
    \else
      {\centering\chaptitlefont\MakeUppercase{##1}\par}%
    \fi}%
  \renewcommand*{\afterchaptertitle}{%
    \par\nobreak
    \ifhcm@num
      \vskip 0.5em\hrule height 0.5pt\vskip 1.4em
    \else
      \vskip 0.8em
    \fi
    \hcm@numfalse}}
\chapterstyle{hcmut}

% Mục lục: chương in hoa đậm; danh mục hình/bảng cùng kiểu tiêu đề không đánh số
\renewcommand{\cftchapterfont}[1]{\bfseries\MakeUppercase{#1}}
\renewcommand{\cftchapterpagefont}{\bfseries}
\setlength{\cftbeforechapterskip}{0.9em plus 0.2em}

% ---------------------------------------------------------------------
%  Cover page (theo mẫu khoa)
% ---------------------------------------------------------------------
\if@vietnamese
  \newcommand{\hcm@reportword}{BÁO CÁO}
  \newcommand{\hcm@lblcommittee}{HỘI ĐỒNG}
  \newcommand{\hcm@lblsupervisor}{GVHD}
  \newcommand{\hcm@lblreviewer}{GVPB}
\else
  \newcommand{\hcm@reportword}{REPORT}
  \newcommand{\hcm@lblcommittee}{COUNCIL}
  \newcommand{\hcm@lblsupervisor}{SUPERVISOR}
  \newcommand{\hcm@lblreviewer}{REVIEWER}
\fi
% Hội đồng và phản biện để dấu chấm chờ điền nếu chưa đặt
\renewcommand{\@defcouncil}{\hcm@dots}
\renewcommand{\@reviewer}{\hcm@dots}

\def\coverpage{
  \pagestyle{empty}
  \large\bfseries

  \begin{tikzpicture}[remember picture,overlay]
    \draw[line width=3pt](
    $(current page.north west) + (3.0cm,-2.0cm)$
    ) rectangle (
    $(current page.south east) + (-2.0cm,2.0cm)$
    );
    \draw[line width=1pt](
    $(current page.north west) + (2.9cm,-1.9cm)$
    ) rectangle (
    $(current page.south east) + (-1.9cm,1.9cm)$
    );
  \end{tikzpicture}

  \vspace*{-2\baselineskip}
  \begin{center}
    \MakeUppercase{\@upperuniname}

    \MakeUppercase{\@uniname}

    \MakeUppercase{\@deptname}
    \vfill
    \includegraphics[scale=0.4]{graphics/hcmut.png}
    \vfill
    \hcm@reportword

    \vspace{0.6em}
    \MakeUppercase{\@reporttype}

    \vspace{1.0em}
    {\parbox[c]{0.88\linewidth}{\centering\@title}}
    \vfill
    {\mdseries\MakeUppercase{\@majorlabel}: \MakeUppercase{\@stumajor}}
  \end{center}
  \vfill
  \begin{center}
    \renewcommand{\arraystretch}{1.15}
    \begin{tabular}{@{}p{3.1cm}@{}c@{\hspace{0.8em}}l@{}}
      \hcm@lblcommittee & : & {\mdseries\@defcouncil} \\
      \hcm@lblsupervisor & : & {\mdseries\@supervisor} \\
      \hcm@lblreviewer & : & {\mdseries\@reviewer} \\
      \multicolumn{3}{c}{---o0o---} \\
      \@stuname
    \end{tabular}
  \end{center}
  \vfill
  \mdseries
  \begin{center}
    \MakeUppercase{\@reportplace}, \@reporttime
  \end{center}
  \normalsize
  \clearpage

  \pagestyle{fancy}
}

% ---------------------------------------------------------------------
%  Trang đầu báo cáo không đánh số chương (Lời cảm ơn, Lời cam đoan, Tóm tắt, ...)
%  Tiêu đề in hoa, đậm, căn giữa như mẫu.
% ---------------------------------------------------------------------
\providecommand{\phantomsection}{}
\newenvironment{preface}[1]{%
  \thispagestyle{plain}%
  \markboth{#1}{#1}%
  \begin{center}
    {\normalfont\fontsize{20}{24}\selectfont\bfseries\MakeUppercase{#1}\par}
  \end{center}
  \vspace{0.4em}
}{%
  \clearpage
}

% Chữ đỏ giữ chỗ cho nội dung nhóm tự điền
\newcommand{\placeholder}[1]{\textcolor{red}{#1}}
