# usage: linecrop.py PAGE SUBSTR OUT  -> crops the NDLOCR line containing SUBSTR (with neighbours), upscaled, split in 2 halves side by side
import sys,re
from PIL import Image
import os; S=os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0])))
pg,sub,out=sys.argv[1:4]
x=open(f'{S}/out-ndl/{pg}.xml').read()
for m in re.finditer(r'<LINE [^>]*X="(\d+)" Y="(\d+)" WIDTH="(\d+)" HEIGHT="(\d+)"[^>]*STRING="([^"]*)"',x):
    X,Y,W,H=map(int,m.groups()[:4]); s=m.group(5)
    k=s.find(sub)
    if k<0: continue
    im=Image.open(f'{S}/pages/{pg}.jpg')
    # vertical position estimate of substring within line
    frac=k/max(1,len(s)); y0=Y+int(H*frac)-120; y1=y0+300+int(H*len(sub)/max(1,len(s)))
    c=im.crop((X-30,max(0,y0),X+W+30,min(im.size[1],y1)))
    c=c.resize((c.size[0]*3,c.size[1]*3),Image.LANCZOS); c.save(out); print('ok',s[:30]); break
else: print('notfound')
