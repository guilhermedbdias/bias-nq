mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore et/corre2.py > et/corre2.txt 2>&1; tail -3 et/corre2.txt; rm -f et/et.pkl
