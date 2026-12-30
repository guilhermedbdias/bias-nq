mkdir -p cache; pip install -q scikit-learn; cd research && ln -sfn ../cache cache
python -c "from data import minutes; print(len(minutes()))"
export OMP_NUM_THREADS=2
(python -W ignore zon/rev2.py > zon/rev2.txt 2>&1) & (python -W ignore zon/lvn2.py > zon/lvn2.txt 2>&1) & wait
tail -2 zon/rev2.txt zon/lvn2.txt
