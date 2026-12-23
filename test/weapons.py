"""The table for weapons.sh: wins, tries and minutes of a win, a row for each weapon and a column for each area."""
import glob,re,sys,os
N='rifle breacher dragon arc longbolt ripsaw swarm frost singularity thresher stickies edge'.split(); T={}
for f in glob.glob(sys.argv[1]+'/*.txt'):
    m=re.match(r'(\d+)_w=(\d+),\d+_(\d+)',os.path.basename(f)); t=open(f).read(); a,w=int(m[1]),int(m[2]); q=T.setdefault((w,a),[0,0,0.0]); q[1]+=1
    if ': done' in t: q[0]+=1; q[2]+=float(re.search(r'done, ([\d.]+)',t)[1])
A=sorted({a for w,a in T}); print(' '*12,*['%12d'%a for a in A])
for w in range(12): print(f'{N[w]:12s}',*['%5d/%-2d %3.1fm'%(T[w,a][0],T[w,a][1],T[w,a][2]/max(1,T[w,a][0])) if (w,a) in T else ' '*12 for a in A])
print('all         ',*['%5d/%-2d     '%(sum(T[w,b][0] for w,b in T if b==a),sum(T[w,b][1] for w,b in T if b==a)) for a in A])
