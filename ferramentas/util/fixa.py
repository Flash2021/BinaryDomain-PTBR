# uso: python -I ferramentas/util/fixa.py N < linhas "ref|PT" (substitui no lote_NNN.txt)
import sys
f='texto/pt/lote_%03d.txt'%int(sys.argv[1])
fix={}
for l in sys.stdin.buffer.read().decode("utf-8").splitlines():
    if '|' in l:
        r,t=l.split('|',1); fix[r.strip()]=t
L=open(f,encoding='utf-8').read().splitlines()
out=[]
for l in L:
    r=l.split('|',1)[0]
    out.append(r+'|'+fix.pop(r) if r in fix else l)
if fix: sys.exit('refs nao achadas: %s'%list(fix))
open(f,'w',encoding='utf-8',newline='\n').write('\n'.join(out)+'\n')
print('ok',f)
