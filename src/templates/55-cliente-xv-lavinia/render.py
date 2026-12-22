# XV Lavinia - telao de LED, loop perfeito de 15s. Tudo depende de t so por ciclos inteiros em 15s.
# uso: python render.py painel|faixa|telao4x1 video        -> out/<arte>_nome_fixo.mp4 e out/<arte>_nome_entra_sai.mp4
#      python render.py painel|faixa 1.2,3.4      -> prints
import sys,os,subprocess,numpy as np,cv2
cv2.setNumThreads(1)
DUR,FPS=15.,30; N=int(DUR*FPS); W0=2*np.pi/DUR; TAU=2*np.pi
A=sys.argv[1]
C={'painel':dict(rect=(20,18,1757,609),ramp=140,amp=15,rot=2.6,rad=190,
      fl=[(150,110),(118,500),(1622,110),(1660,500)],
      split=[(0,352),(690,352),(735,338),(815,343),(880,362),(1000,370),(1774,370)],nome=(562,80,1195,530),div=(585,520,1188,594),dia=(887,556),und=1.),
   'faixa':dict(rect=(17,21,1759,243),ramp=80,amp=11,rot=3.,rad=120,
      fl=[(137,78),(95,188),(1640,78),(1665,188)],
      split=[(0,122),(800,122),(845,129),(880,136),(925,147),(945,150),(1000,151),(1774,151)],nome=(730,27,1040,216),div=(738,213,1034,257),dia=(887,235),und=.62)}
_s=960/1228; _x4=lambda x:round(x*_s+(0 if x<460 else 960-887*_s if x<1314 else 1920-1774*_s),1)   # painel -> telao 4:1 (ver montar_4x1.py)
_p=C['painel']; _b=lambda b:(int(_x4(b[0])),int(b[1]*_s),int(_x4(b[2])),int(b[3]*_s))
C['telao4x1']=dict(rect=_b(_p['rect']),ramp=110,amp=12,rot=2.6,rad=150,fl=[(_x4(a),b*_s) for a,b in _p['fl']],
      split=[(0,352*_s)]+[(_x4(a),b*_s) for a,b in _p['split'][1:-1]]+[(1920,370*_s)],nome=_b(_p['nome']),div=_b(_p['div']),und=.8)
C=C[A]
rd=lambda n,f=-1:cv2.imread(f'midia/{A}_{n}.png',f)
bg=rd('fundo',1).astype(np.float32); MG=64 if A=='telao4x1' else 0; H,W=bg.shape[0]-2*MG,bg.shape[1]; U=C['und']
def pre(n):
    a=rd(n).astype(np.float32); al=a[:,:,3:]/255; return np.dstack([a[:,:,:3]*al,al])   # premultiplicado
FLO=pre('flores'); NOM=pre('nome'); DIV=pre('div')
# nome x divisor: o rabo do L entra na faixa do divisor; separa pela altura (menos no losango)
_y,_x=np.mgrid[0:H,0:W]; lim,topo,mei=(532,519,30) if A=='painel' else (222,211,20)
if A!='telao4x1': _d=((_y>=2*lim)|((_y>=2*topo)&(abs(_x-W/2)<2*mei)))[:,:,None]; _t=np.maximum(NOM,DIV); DIV=_t*_d; NOM=_t*(1-_d)
if A=='faixa':  # a linha de baixo da moldura fica fixa: completa atras do divisor e sai da camada do divisor
    a,b=2*738-6,2*1034+6; m=(a+b)//2; l0,l1=2*234,2*250
    FLO[l0:l1,a:m]=FLO[l0:l1,a-(m-a):a]; FLO[l0:l1,m:b]=FLO[l0:l1,b:b+(b-m)]
    DIV[(_y>=l0)&(abs(_x-W/2)>44)]=0
cl=lambda x,a=0.,b=1.:np.clip(x,a,b)
def ss(a,b,x): k=cl((x-a)/(b-a)); return k*k*(3-2*k)
rng=np.random.default_rng(15)
ys,xs=np.mgrid[0:H,0:W].astype(np.float32)
q=4; hy,hx=np.mgrid[0:H//q,0:W//q].astype(np.float32); hy=hy*q+q/2; hx=hx*q+q/2
up=lambda m:cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
# brilhinhos do proprio fundo separados p/ cintilar
_md=cv2.medianBlur(bg.astype(np.uint8),15).astype(np.float32); _e=(np.maximum(bg-_md-8,0)/(bg+1)); _g=ss(150,90,_md.max(2))  # onde o cetim ja e claro nao separa
spk=bg*(_e.max(2)*_g)[:,:,None]; base=bg-spk  # mesma cor nas duas camadas (sem ponto verde)
tw=cv2.resize(rng.random((H//26,W//26)).astype(np.float32)*TAU,(W,H),interpolation=cv2.INTER_NEAREST); twk=cv2.resize(rng.integers(3,9,(H//26,W//26)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)
# --- cetim
CX,CY=W/2,H/2
vinh=1-.45*np.exp(-(((hx-CX)/(760*U+120))**2+((hy-CY*.95)/(H*.55))**2)**1.5)
def cetim(t):
    w=W0*t
    dy=(34*np.sin(TAU*hx/1900-2*w+hy/520)+17*np.sin(TAU*hx/870+3*w+hy/300)+6*np.sin(TAU*hx/390-5*w))*(.75 if U<1 else 1)
    dx=30*np.sin(hy/330+hx/900-2*w)+12*np.sin(hy/170-hx/500+3*w)
    mx=up((hx+dx).astype(np.float32)); my=up((hy+dy+MG).astype(np.float32))
    b=cv2.remap(base,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    s=cv2.remap(spk,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    s*=(.75+.75*np.sin(tw+twk*w))[:,:,None]
    luz=1.05+.34*np.sin(TAU*(hx+hy*.6)/1500-3*w)+.16*np.sin(TAU*(hx-hy)/2300+2*w)
    # dobras de luz novas correndo pelo tecido (dao vida ao miolo escuro)
    f=np.zeros((H//q,W//q),np.float32); Ly=1228*.62*(.62 if U<1 else 1)
    for a,k,ph,g in ((1.,2,0.,.62),(1.45,3,2.1,.42),(.7,1,4.,.4)):
        p=hy/Ly*a+.34*np.sin(TAU*hx/2100*a-k*w+ph)+.15*np.sin(TAU*hx/940+(k+1)*w+ph*2+hy/500)+.0002*hx*a
        r=.5+.5*np.cos(TAU*p+ph); env=.5+.5*np.sin(TAU*hx/2700*a-w*k+ph*1.7)
        f+=g*env*(r**22+.30*r**5)
    f*=vinh
    L=up(luz.astype(np.float32)*(.55+.45*vinh)); F=up(f.astype(np.float32))
    b=b*L[:,:,None]+s
    b[:,:,0]+=F*178; b[:,:,1]+=F*F*52; b[:,:,2]+=F*118
    return b
# --- flores ao vento
X0,Y0,X1,Y1=[2*v for v in C['rect']]
d=np.minimum(np.minimum(hx-X0,X1-hx),np.minimum(hy-Y0,Y1-hy)); wgt=ss(4,C['ramp'],d)
lado=ss(1000*U+60,700*U+60,np.minimum(hx,W-hx)); wgt=wgt*lado
sombra=cv2.GaussianBlur(np.roll(FLO[:,:,3],(8,5),(0,1)),(0,0),9)
def flores(t):
    w=W0*t; am=C['amp']; fz=hx/520+hy/430
    raj=.75+.25*np.sin(w+hx/1500)   # rajadas
    dx=am*raj*(np.sin(3*w-fz)+.35*np.sin(7*w-fz*2.1)); dy=.55*am*raj*(np.sin(3*w-fz+1.1)+.4*np.sin(5*w+fz*1.7))
    dx=dx+3.2*U*np.sin(TAU*hy/150+8*w-hx/70); dy=dy+3.2*U*np.sin(TAU*hx/165-7*w+hy/80)
    for i,(cx,cy) in enumerate(C['fl']):
        cx*=2;cy*=2; g=np.exp(-((hx-cx)**2+(hy-cy)**2)/(2*C['rad']**2))
        th=np.deg2rad(C['rot'])*(np.sin(3*w+i*1.9)+.4*np.sin(5*w+i*.8))*g
        pz=1+.022*np.sin(4*w+i*2.3)*g
        rx,ry=hx-cx,hy-cy; dx=dx+(-th*ry+(pz-1)*rx); dy=dy+(th*rx+(pz-1)*ry)
    mx=up((hx-dx*wgt).astype(np.float32)); my=up((hy-dy*wgt).astype(np.float32))
    return cv2.remap(FLO,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),cv2.remap(sombra,mx,my,cv2.INTER_LINEAR)
# --- brilho circulando na moldura: 2 cometas opostos, volta de 10s (padrao fecha a cada 5s)
RW,RH=X1-X0,Y1-Y0; P=2*(RW+RH)
px,py=cl(hx,X0,X1),cl(hy,Y0,Y1); ds=np.stack([np.abs(hy-Y0),np.abs(hx-X1),np.abs(hy-Y1),np.abs(hx-X0)]); lad=ds.argmin(0)
def mapa(gx,gy):
    a,b=cl(gx,X0,X1),cl(gy,Y0,Y1); D=np.stack([np.abs(gy-Y0),np.abs(gx-X1),np.abs(gy-Y1),np.abs(gx-X0)]); l=D.argmin(0)
    return np.choose(l,[a-X0,RW+b-Y0,RW+RH+X1-a,2*RW+RH+Y1-b]).astype(np.float32),D.min(0).astype(np.float32)
SM,DM=mapa(hx,hy)                               # halo em 1/4
S2,D2=mapa(xs[::2,::2]+.5,ys[::2,::2]+.5)       # nucleo em 1/2
def pt(s):
    s=s%P
    if s<RW:return X0+s,Y0
    if s<RW+RH:return X1,Y0+s-RW
    if s<2*RW+RH:return X1-(s-RW-RH),Y1
    return X0,Y1-(s-2*RW-RH)
def cauda(S,h,T):
    b=(h-S)%P; return np.exp(-b/T)+np.exp(-(P-b)/16)
def gspr(r,p=1.):
    y,x=np.mgrid[-r:r+1,-r:r+1].astype(np.float32); return np.exp(-(x*x+y*y)/(2*(r/3)**2))**p
def estrela(r):
    y,x=np.mgrid[-r:r+1,-r:r+1].astype(np.float32); R=np.hypot(x,y)
    s=np.exp(-np.abs(y)/1.5)*np.exp(-np.abs(x)/(r*.24))+np.exp(-np.abs(x)/1.5)*np.exp(-np.abs(y)/(r*.24))
    dg=np.exp(-np.abs(x-y)/1.6)*np.exp(-R/(r*.10))+np.exp(-np.abs(x+y)/1.6)*np.exp(-R/(r*.10))
    return (s+.5*dg+1.2*np.exp(-R*R/(2*(r*.05+1)**2)))*ss(r,r*.6,R)
PT={r:gspr(r) for r in range(2,9)}; ST={r:estrela(r) for r in (18,28,44,70,150)}
def add(im,sp,x,y,k,col):
    r=sp.shape[0]//2; x,y=int(round(x)),int(round(y)); a,b,c,e=max(0,x-r),max(0,y-r),min(W,x+r+1),min(H,y+r+1)
    if a>=c or b>=e or k<=.004:return
    im[b:e,a:c]+=sp[b-y+r:e-y+r,a-x+r:c-x+r,None]*(np.array(col,np.float32)*k)
LIL,BR=(255,150,225),(255,240,250)
NC=170; cs=np.sort(rng.random(NC)*P/2); cv=rng.normal(0,1,(NC,2)); cr=rng.integers(3,7,NC); cp=rng.random(NC)*TAU
def heads(t): h=(t/10*P)%P; return h,(h+P/2)%P
def cometa(im,t):
    halo=sum(cauda(SM,h,560) for h in heads(t))*(np.exp(-DM/26)*.42+np.exp(-DM/90)*.16); halo=up(halo.astype(np.float32))
    nuc=sum(cauda(S2,h,430) for h in heads(t))*np.exp(-(D2/4.2)**2); nuc=cv2.resize(nuc,(W,H),interpolation=cv2.INTER_LINEAR)
    for i,(a,b) in enumerate(zip(LIL,BR)): im[:,:,i]+=halo*a*(.45 if i==1 else 1)+nuc*b*1.05
    for j in range(NC):                       # poeira que o cometa deixa
        for o in (0,P/2):
            for h in heads(t)[:1]:
                age=(((h-cs[j]-o)%(P/2))/P)*10
                if age>2.6: continue
                x,y=pt(cs[j]+o+(0 if True else 0)); k=np.exp(-age*1.25)*min(1,age*9)*(.55+.45*np.sin(cp[j]+age*17))
                add(im,PT[cr[j]],x+cv[j,0]*(6+22*age),y+cv[j,1]*(4+16*age)+7*age*age,k*1.1,BR)
    for h in heads(t):
        x,y=pt(h); pul=.9+.1*np.sin(W0*t*36); add(im,ST[150],x,y,.95*pul,BR); add(im,gl120,x,y,.5,LIL)
gl120=gspr(170)
luzs=lambda t:up((sum(cauda(SM,h,380) for h in heads(t))*np.exp(-DM/120)).astype(np.float32))
# --- poeira no ar
NP={'painel':330,'faixa':210,'telao4x1':360}[A]; pz=[]
for i in range(NP):
    lx=rng.random(); x=rng.random()*W
    if abs(x-CX)<560*U and rng.random()<.6: x=(rng.random()*.34+(.0 if lx<.5 else .66))*W
    pz.append((x,rng.random()*H,rng.integers(2,5),rng.random(),rng.normal(0,55),-rng.random()*70-15,int(rng.integers(2,6)) ,rng.random()*TAU,int(rng.integers(1,3))))
def poeira(im,t):
    for x,y,r,o,vx,vy,k,ph,n in pz:
        f=(t/DUR*n+o)%1; a=np.sin(np.pi*f)**1.2*(.5+.5*np.sin(ph+W0*t*k*4))
        add(im,PT[r+1],x+vx*2*(f-.5)+16*np.sin(TAU*f+ph),y+vy*2*(f-.5),a*.95,(255,205,245))
gt=[(rng.random()*W,rng.random()*H,rng.random()*DUR,int(rng.choice([28,44]))) for _ in range(12 if A=='faixa' else 16)]
def pisca(im,t,L,dur=.9):
    for x,y,o,r in L:
        f=((t-o)%DUR)/dur
        if f<1: add(im,ST[r],x,y,np.sin(np.pi*f)**2*.95,BR)
# --- nome
bx0,by0=2*min(C['nome'][0],C['div'][0])-90,max(0,2*C['nome'][1]-60); bx1,by1=2*max(C['nome'][2],C['div'][2])+90,min(H,2*C['div'][3]+30)
SL=np.s_[by0:by1,bx0:bx1]; nh,nw=by1-by0,bx1-bx0; ny,nx=np.mgrid[0:nh,0:nw].astype(np.float32); gx,gy=nx+bx0,ny+by0
sy=np.interp(gx[0]/2,*zip(*C['split']))*2; upm=ss(1.5,-1.5,gy-sy[None])[:,:,None].astype(np.float32)
Nn=NOM[SL]; XV=Nn*upm; LV=Nn*(1-upm); DV=DIV[SL]; TOT=np.maximum(Nn,DV)
shad=lambda a,s=11,o=8:cv2.GaussianBlur(np.roll(a,(o,o//2),(0,1)),(0,0),s)
aur=cv2.GaussianBlur(TOT[:,:,3],(0,0),38)
rs=[(np.where(LV[:,:,3].max(0)>.5)[0][[0,-1]]),(np.where(XV[:,:,3].max(0)>.5)[0][[0,-1]])]
rx=lambda e:(nx-e[0])/(e[1]-e[0])
noise=cv2.GaussianBlur(rng.random((nh,nw)).astype(np.float32),(0,0),5); noise=(noise-noise.min())/(noise.max()-noise.min()); noise=cl((noise-.5)*1.9+.5)
yy,xx=np.where(TOT[:,:,3]>.8); pick=rng.choice(len(xx),900 if A=='faixa' else 1500,False); EX=[(xx[i],yy[i],rng.integers(2,6),rng.normal(0,1),rng.random(),rng.random()*TAU) for i in pick]
tips=[(bx0+xx[i],by0+yy[i]) for i in rng.choice(np.where(TOT[yy,xx,1]>225)[0],14)]
def compor(im,Lr,t,k=1.,varre=()):
    R=im[SL]; a=Lr[:,:,3]
    R*=(1-.75*shad(a)[:,:,None]); 
    au=cv2.GaussianBlur(a[::4,::4],(0,0),10); au=cv2.resize(au,(nw,nh)); p=.30+.10*np.sin(W0*t*3); R+=au[:,:,None]*np.array((190,14,120),np.float32)*p*k
    R*=1-a[:,:,None]; c=Lr[:,:,:3]
    lum=c[:,:,1]/255
    for t0 in varre:
        u=((t-t0)%DUR)/1.7
        if u<1:
            pos=-500*U+u*(nw+1000*U+nh*.45); b=np.exp(-((nx+ny*.45-pos)/(75*U+14))**2); c=c+(b*(lum*.55+.45*a)*205)[:,:,None]
    R+=c
def fixo(im,t):
    compor(im,TOT,t,varre=(1.2,6.2,11.2))
    pisca(im,t,[(x,y,.8+i*DUR/14,44 if i%2 else 70) for i,(x,y) in enumerate(tips)],1.0)
def zoom(L,s,cy):
    if abs(s-1)<1e-3:return L
    M=np.float32([[s,0,(1-s)*nw/2],[0,s,(1-s)*cy]]); return cv2.warpAffine(L,M,(nw,nh),flags=cv2.INTER_LINEAR)
eo=lambda x:1-(1-cl(x))**3
def entra_sai(im,t):
    if t<.5 or t>14.2: return
    w=.10; quente=np.zeros((nh,nw),np.float32); L=np.zeros_like(TOT); cab=[]
    for G,e,a,b,cy in ((XV,rs[1],.5,2.3,nh*.3),(LV,rs[0],1.9,4.0,nh*.65)):
        u=(t-a)/(b-a)
        if u<=0: continue
        g=zoom(G,1+.10*(1-eo(u*.9)),cy); r=rx(e)+.10*(ny/nh-.5); pr=cl(u)**.9*1.32-.12
        m=ss(pr,pr-w,r); g=g*m[:,:,None]; L=np.where(g[:,:,3:]>L[:,:,3:],g,L)
        if u<1: quente+=g[:,:,3]*np.exp(-cl((pr-r)/.10,0,9))*1.0; cab.append((e[0]+pr*(e[1]-e[0]),cy,u,e,a))
    u=eo((t-3.3)/1.3)
    if u>0:
        m=ss(u*nw*.56,u*nw*.56-60,np.abs(nx+bx0-CX)); g=DV*m[:,:,None]; L=np.maximum(L,g)
        if u<.99: quente+=g[:,:,3]*np.exp(-cl((u*nw*.56-np.abs(nx+bx0-CX))/80,0,9))
    # saida: o nome se desfaz em brilho, da esquerda p/ direita
    v=(t-11.0)/2.4; rr=(nx/nw*.62+noise*.38)
    if v>0:
        p=v*1.16-.08; m=ss(p,p+.07,rr); a0=L[:,:,3]; quente+=a0*np.exp(-np.abs(rr-p-.05)/.035)*.9; L=L*m[:,:,None]
    L=L.copy(); compor(im,L,t,varre=(5.0,8.2)); im[SL]+=(quente[:,:,None]*np.array((255,205,240),np.float32)*.9)
    gq=cv2.GaussianBlur(quente[::4,::4],(0,0),9); im[SL]+=cv2.resize(gq,(nw,nh))[:,:,None]*np.array((255,90,200),np.float32)*1.1
    for x,cy,uu,e,a in cab:                          # poeira na ponta da escrita
        for i,(ex,ey,r,vx,o,ph) in enumerate(EX[:420]):
            q0=(ex-e[0])/(e[1]-e[0])
            if not 0<=q0<=1: continue
            if (ey<sy[ex]-by0)!=(a<1): continue
            tb=a+((q0+.12)/1.32)**(1/.9)*(2.1 if a>1 else 1.8); ag=t-tb
            if 0<ag<1.1: add(im,PT[r+1],bx0+ex+vx*34*ag*U,by0+ey-30*ag*U+50*ag*ag*U+(o-.5)*50*U,np.exp(-ag*3)*(.6+.4*np.sin(ph+ag*22)),BR)
    if 4.7<t<11: pisca(im,t,[(x,y,4.8+i*.42,44 if i%2 else 70) for i,(x,y) in enumerate(tips)],.95)
    if v>0:
        for ex,ey,r,vx,o,ph in EX:
            tb=((ex/nw*.62+noise[ey,ex]*.38)+.05)/1.16*2.4; ag=(t-11.0)-tb
            if 0<ag<1.6: 
                k=(1-ag/1.6)**1.6*(.6+.4*np.sin(ph+ag*20))
                add(im,PT[r],bx0+ex+(70+60*o)*ag*U+vx*40*ag*U+14*np.sin(ph+ag*4)*U,by0+ey-(50+120*o)*ag*U-30*ag*ag*U,k*min(1,(3.35-(t-11.0))*3+.0) if t>14 else k,BR)
grao=[rng.normal(0,1.3,(H,W,1)).astype(np.float32) for _ in range(5)]
def quadro(t,f):
    im=cetim(t); poeira(im,t)
    F,s=flores(t); im*=(1-.7*s[:,:,None])
    lz=luzs(t)
    im*=1-F[:,:,3:]; im+=F[:,:,:3]*(1+.95*lz[:,:,None])
    pisca(im,t,gt); out=[]
    for fn in (fixo,entra_sai):
        i2=im.copy(); fn(i2,t); cometa(i2,t); i2+=grao[f%5]
        # ombro suave nos realces (evita estourar)
        out.append(np.where(i2>205,205+50*(1-np.exp(-(i2-205)/50)),i2).clip(0,255).astype(np.uint8))
    return out
if __name__=='__main__':
    os.makedirs('out',exist_ok=True); NM=('nome_fixo','nome_entra_sai')
    if sys.argv[2]!='video':
        for v in sys.argv[2].split(','):
            for n,i in zip(NM,quadro(float(v)%DUR,round(float(v)*FPS))): cv2.imwrite(f'out/{A}_{n}_{v}.jpg',i,[1,93])
        sys.exit()
    K=4; pid=[]
    for k in range(K):
        p=os.fork()
        if p==0:
            enc=[subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-threads','2','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'out/_{A}_{n}_{k}.mp4'],stdin=subprocess.PIPE) for n in NM]
            for f in range(N*k//K,N*(k+1)//K):
                for e,i in zip(enc,quadro(f/FPS,f)): e.stdin.write(i.tobytes())
                if k==0 and f%20==0: print(A,f,'/',N//K,flush=True)
            for e in enc: e.stdin.close(); e.wait()
            os._exit(0)
        pid.append(p)
    ok=all(os.waitpid(p,0)[1]==0 for p in pid)
    for n in NM:
        open(f'out/_{A}.txt','w').write(''.join(f"file '_{A}_{n}_{k}.mp4'\n" for k in range(K)))
        subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'out/_{A}.txt','-c','copy','-movflags','+faststart',f'out/{A}_{n}.mp4'])
    print('fim',A,ok)
