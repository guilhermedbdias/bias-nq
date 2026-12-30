mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore zon/lvn5.py > zon/lvn5.txt 2>&1; tail -2 zon/lvn5.txt
