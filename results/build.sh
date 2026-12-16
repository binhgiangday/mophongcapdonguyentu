set -eu
for pass in 1 2; do pdflatex -halt-on-error -interaction=nonstopmode report.tex > /tmp/topic06-tex.log; done
pdfinfo report.pdf | grep Pages
grep -E 'Overfull|Warning|Underfull' report.log || true
pdftotext -layout report.pdf /tmp/topic06-text
awk 'BEGIN{RS="\f"}{print NR,length($0),substr($0,75,60)}' /tmp/topic06-text
pdftoppm -scale-to 300 -png report.pdf /tmp/topic06page
montage /tmp/topic06page-*.png -tile 4x -geometry +2+2 /tmp/topic06proof.jpg
