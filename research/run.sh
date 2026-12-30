mkdir -p cache; pip install -q scikit-learn; cd research && ln -sfn ../cache cache
python -c "from data import minutes; print(len(minutes()))"
export OMP_NUM_THREADS=2
(python -W ignore zon/rev.py > zon/rev.txt 2>&1) & (python -W ignore zon/lvn.py > zon/lvn.txt 2>&1) & wait
tail -3 zon/rev.txt zon/lvn.txt
