# Gera o "esboço a lápis" de cada recorte (XDoG + contorno do alfa) → midia/sk_<n>.png (traço lilás-grafite sobre transparente)
import sys,glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
INK=np.array([94,84,112])
for f in sorted(glob.glob('midia/cut_*.png')):
    im=Image.open(f).convert('RGBA');s=1100/max(im.size)
    if s>1: im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    a=np.asarray(im).astype(float)/255;al=a[...,3];g=(a[...,:3]@[.3,.59,.11])*al+(1-al)
    k=max(im.size)/700
    g1=nd.gaussian_filter(g,1.0*k);g2=nd.gaussian_filter(g,1.6*k);D=g1-.985*g2
    line=np.clip(1-np.tanh(-(D)*90),0,1);line=1-line           # 0 = sem traço, 1 = traço
    line=np.clip((line-.08)*1.6,0,1)
    edge=np.clip(nd.gaussian_gradient_magnitude(al,1.2*k)*3*k,0,1)   # contorno da peça
    st=np.clip(np.maximum(line*(al>.5),edge),0,1)
    st=nd.gaussian_filter(st,.5)
    out=np.zeros((*st.shape,4));out[...,:3]=INK/255;out[...,3]=st**.9*.95
    n=f.split('cut_')[1]
    Image.fromarray((out*255).astype(np.uint8),'RGBA').save('midia/sk_'+n)
    im.save(f)  # recorte no mesmo tamanho do esboço
    print(n,im.size)
