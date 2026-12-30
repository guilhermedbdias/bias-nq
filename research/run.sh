mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore zon/lvn7.py > zon/lvn7.txt 2>&1; tail -2 zon/lvn7.txt
