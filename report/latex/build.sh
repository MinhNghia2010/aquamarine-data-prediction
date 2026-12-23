o="-interaction=nonstopmode -halt-on-error --enable-installer"
pdflatex $o DoAn.tex >build.log 2>&1 && bibtex DoAn >>build.log 2>&1; pdflatex $o DoAn.tex >>build.log 2>&1 && pdflatex $o DoAn.tex >>build.log 2>&1
