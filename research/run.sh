mkdir -p cache; cd research && ln -sfn ../cache cache
export OMP_NUM_THREADS=2
python -W ignore zon/lvn3.py > zon/lvn3.txt 2>&1
cat zon/lvn3.txt
