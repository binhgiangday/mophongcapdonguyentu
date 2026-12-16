import numpy as np, gzip, subprocess, csv
with open('models.csv','w') as f:
 w=csv.writer(f)
 w.writerow('series D_nm N0 deleted remaining nominal_pct deleted_pct'.split())
 for name,n in [('full',36),('pilot',18)]:
  with open(name+'.atomsk.log','w') as log:
   subprocess.run(['atomsk','--create','bcc','3.304','Ta','-duplicate',str(n),str(n),str(n*4//3),name+'.lmp','-overwrite'],stdout=log,check=True)
  lines=open(name+'.lmp').readlines()
  L=np.array([n,n,n*4//3])*3.304
  N=2*n*n*(n*4//3)
  x=np.loadtxt(lines[15:],max_rows=N)[:,2:5]
  assert len(x)==N
  for d in [0,15,25,35]:
   keep=(np.linalg.norm(x-L/2,axis=1)>d/2)|(d==0)
   m=keep.sum()
   w.writerow([name,d/10,N,N-m,m,100*np.pi*d**3/6/L.prod(),100*(1-m/N)])
   with gzip.open(f'{name}{d}.lmp.gz','wt') as g:
    g.write(''.join(lines[:15]).replace(str(N)+'  atoms',str(m)+'  atoms'))
    for i,p in enumerate(x[keep],1):g.write('%d 1 %.4f %.4f %.4f\n'%(i,*p))
