mkdir -p cache; cd research && ln -sfn ../cache cache; pip install -q scikit-learn matplotlib; export PYTHONWARNINGS=ignore
python niv/exemplos.py > niv/exemplos.txt 2>&1
python niv/imagem.py > niv/imagem.txt 2>&1; tail -3 niv/imagem.txt
