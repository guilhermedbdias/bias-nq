mkdir -p cache; cd research && ln -sfn ../cache cache; pip install -q scikit-learn
python -W ignore niv/exemplos.py > niv/exemplos.txt 2>&1 &
[ -f cache/niv.pkl ] || python -W ignore niv/estudo.py > niv/estudo.txt 2>&1; (python -W ignore niv/ajusta.py > niv/ajusta.txt 2>&1 &
 python -W ignore niv/direcao.py > niv/direcao.txt 2>&1 & wait); wait; tail -3 niv/ajusta.txt
