mkdir -p cache; cd research && ln -sfn ../cache cache && python ${1:-build.py}
