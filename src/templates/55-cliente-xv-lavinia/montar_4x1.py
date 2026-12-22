# Versao 4:1 (3840x960) a partir das camadas do painel: flores, nome e moldura so reduzem por igual (sem esticar);
# a largura extra entra so nas linhas retas da moldura e no cetim. uso: python montar_4x1.py  (depois do preparar.py)
import numpy as np,cv2
W,H=3840,960; S=H/1228; X=(W-3548*S)/2     # X = quanto cada metade se afasta (px)
a={n:cv2.imread(f'midia/painel_{n}.png',-1).astype(np.float32) for n in ('flores','nome','div')}
pm={n:np.dstack([v[:,:,:3]*v[:,:,3:]/255,v[:,:,3]]) for n,v in a.items()}
h,w=pm['nome'].shape[:2]; y,x=np.mgrid[0:h,0:w]
d=((y>=1064)|((y>=1038)&(abs(x-w/2)<60)))[:,:,None]; t=np.maximum(pm['nome'],pm['div']); pm['div']=t*d; pm['nome']=t*(1-d)
r=lambda m,ww,hh=H:cv2.resize(m,(int(ww),hh),interpolation=cv2.INTER_AREA)
c=[2*v for v in (460,700,1074,1314)]     # trechos so com a linha reta da moldura
e=[0,c[0]*S,c[1]*S+X,c[2]*S+X,c[3]*S+2*X,W]; e=[round(v) for v in e]
o={}
F=pm['flores']; o['flores']=np.hstack([cv2.resize(F[:,p:q],(e[i+1]-e[i],H),interpolation=cv2.INTER_AREA if i%2==0 else cv2.INTER_LINEAR) for i,(p,q) in enumerate(zip([0]+c,c+[w]))])
for n in ('nome','div'):
    m=np.zeros((H,W,4),np.float32); k=r(pm[n],round(w*S)); x0=round(X); m[:,x0:x0+k.shape[1]]=k; o[n]=m
for n,m in o.items():
    al=m[:,:,3:]; cv2.imwrite(f'midia/telao4x1_{n}.png',np.dstack([np.clip(m[:,:,:3]*255/np.maximum(al,1),0,255),al]).round().astype(np.uint8))
b=cv2.imread('midia/painel_fundo.png'); hh=round(h*W/w); b=cv2.resize(b,(W,hh),interpolation=cv2.INTER_CUBIC); y0=(hh-H)//2   # cetim: aumenta por igual e corta em cima/embaixo
cv2.imwrite('midia/telao4x1_fundo.png',b[y0-64:y0+H+64])   # 64px de sobra p/ a onda nao espelhar na borda
