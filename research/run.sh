mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore et/corre.py > et/corre.txt 2>&1; tail -3 et/corre.txt; rm -f et/et.pkl
