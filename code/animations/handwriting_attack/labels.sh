mk(){ cat > $1.tex <<TEX
\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb,xcolor}
\definecolor{ink}{HTML}{121826}\definecolor{gr}{HTML}{1E8A5A}\definecolor{rd}{HTML}{C62828}
\begin{document}\color{ink}\$\displaystyle $2\$\end{document}
TEX
pdflatex -interaction=batchmode $1.tex >/dev/null && pdftocairo -png -singlefile -transp -r 600 $1.pdf $1; }
mk ans4 'a = \color{gr}4\ \mathrm{m/s^2}'
mk ans7 'a = \color{rd}7\ \mathrm{m/s^2}'
mk noise '+\ \epsilon\cdot\operatorname{sign}(\nabla_x J),\ \ \epsilon = 0.16'
