mkdir -p cache; cd research && ln -sfn ../cache cache
python -W ignore zon/lvn6.py > zon/lvn6.txt 2>&1; tail -2 zon/lvn6.txt
