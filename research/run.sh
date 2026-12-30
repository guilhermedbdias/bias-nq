mkdir -p cache; cd research && ln -sfn ../cache cache
python -c "from data import minutes; print(len(minutes()))"
export OMP_NUM_THREADS=2
python -W ignore zon/rev3.py > zon/rev3.txt 2>&1
cat zon/rev3.txt
