mkdir -p cache; cd research && ln -sfn ../cache cache
export OMP_NUM_THREADS=2
python -W ignore zon/lvn4.py > zon/lvn4.txt 2>&1
tail -c 300 zon/lvn4.txt
