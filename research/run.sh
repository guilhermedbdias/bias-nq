mkdir -p cache; cd research && ln -sfn ../cache cache; pip install -q scikit-learn; export PYTHONWARNINGS=ignore
python niv/exemplos.py > niv/exemplos.txt 2>&1
[ -f cache/niv2.pkl ] || python niv/estudo.py > niv/estudo.txt 2>&1
python niv/fecho.py > niv/fecho.txt 2>&1 &
python niv/refino.py > niv/refino.txt 2>&1; wait; tail -3 niv/refino.txt
