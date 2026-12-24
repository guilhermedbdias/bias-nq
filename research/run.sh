mkdir -p cache; cd research && ln -sfn ../cache cache
(python corre.py > o1.txt 2>&1) & (python horas.py 2>&1 | sed -n '/^convertido/,/^hora/p' > o2.txt) & (python build.py > o3.txt 2>&1 && python grid.py >> o3.txt 2>&1) & wait
tail -n 60 o1.txt o2.txt o3.txt
