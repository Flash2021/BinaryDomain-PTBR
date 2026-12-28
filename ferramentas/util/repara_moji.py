import glob
tot=0
for f in sorted(glob.glob('texto/pt/lote_*.txt')):
    L=open(f,encoding='utf-8').read().split('\n')
    n=0
    for i,l in enumerate(L):
        try:
            r=l.encode('cp1252').decode('utf-8')
        except (UnicodeEncodeError,UnicodeDecodeError):
            continue
        if r!=l:
            L[i]=r; n+=1; print(f[-7:-4],r[:90])
    if n:
        open(f,'w',encoding='utf-8',newline='\n').write('\n'.join(L)); tot+=n
print('reparadas',tot)
