mk(){ cat > $1.tex <<TEX
\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb,xcolor}
\definecolor{ink}{HTML}{121826}\definecolor{pk}{HTML}{D0127F}\definecolor{bl}{HTML}{2559B8}\definecolor{or}{HTML}{A6441A}
\begin{document}\color{ink}\$\displaystyle $2\$\end{document}
TEX
pdflatex -interaction=batchmode $1.tex >/dev/null && pdftocairo -png -singlefile -transp -r 600 $1.pdf $1; }
mk x 'x'
mk xadv '\color{pk}x_{\mathrm{adv}}'
mk grad '\nabla_{x} J'
mk sgn '\operatorname{sign}(\nabla_{x} J)'
mk eps '\epsilon'
mk epsbox '\|\eta\|_\infty \le \epsilon'
mk delta '\Delta\,\text{score} = w^{\top}\eta = \epsilon\,\|w\|_1'
mk n '\text{grows with } n'
mk rowg '\nabla_{x} J'
mk rows '\operatorname{sign}(\cdot)'
mk rowe '\epsilon\cdot\operatorname{sign}(\cdot)'
