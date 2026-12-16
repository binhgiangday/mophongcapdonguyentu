set -eu
"$PLOT_PY" figures.py pilot
"$PLOT_PY" audit.py pilot
"$PLOT_PY" tables.py
"$PLOT_PY" offset.py
