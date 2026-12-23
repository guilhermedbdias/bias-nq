import sys
from pynescript.ast import parse
for f in sys.argv[1:]:
    try:t=parse(open(f).read());print(f.split('/')[-1],'sintaxe ok',len(t.body))
    except Exception as e:print(f.split('/')[-1],type(e).__name__,str(e)[:300])
