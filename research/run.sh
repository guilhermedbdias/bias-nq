mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore et/tarde.py > et/tarde.txt 2>&1; tail -3 et/tarde.txt
