mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore et/corre3.py > et/corre3.txt 2>&1; tail -3 et/corre3.txt
