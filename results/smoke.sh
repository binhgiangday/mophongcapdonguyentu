set -eu
t=$(mktemp -d)
mkdir "$t/results"
ln -s "$PWD"/../{activate.sh,.atomistic-tools,.pixi} "$t/"
ln -s "$PWD"/{SHA256SUMS,Ta1*,ta.in} "$t/results/"
ln -s "$PWD/pilot0.lmp.gz" "$t/results/full35.lmp.gz"
sed -e 's/in 35 0 15 25/in 35/' -e 's/run 30000 upto/run 10 upto/' -e 's/run 200000 upto/run 20 upto/' -e 's/restart 5000/restart 10/' production.sh > "$t/results/test.sh"
cd "$t/results"
bash test.sh || { tail live/*pull*log; exit 1; }
mv live/full35.pull.done old
sed -i 's/run 20 upto/run 30 upto/' test.sh
bash test.sh || { tail live/*pull*log; exit 1; }
grep -hE '^ +[0-9]+ +|ERROR|WARNING' live/*pull*log|tail -6
