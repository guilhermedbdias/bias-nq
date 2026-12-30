mkdir -p cache; cd research && ln -sfn ../cache cache; pip install -q scikit-learn; export PYTHONWARNINGS=ignore
python niv/exemplos.py > niv/exemplos.txt 2>&1 &
python niv/estudo.py > niv/estudo.txt 2>&1
python niv/direcao.py > niv/direcao.txt 2>&1 &
python niv/final.py > niv/final.txt 2>&1; wait; tail -3 niv/final.txt
