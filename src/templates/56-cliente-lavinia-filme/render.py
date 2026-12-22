# Filme fotografico p/ telao de LED 4x1 m (3840x960, 60fps). Loop perfeito: a tira tem L px e anda V px/quadro.
# uso: python render.py video | python render.py 0,20.5  (prints)
import sys,os,subprocess,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H,FPS,V=3840,960,60,4; L=17280; N=L//V            # 72 s
FY,FH=135,690                                       # faixa das fotos
ORD=[6806,6805,6786,6787,6804,6810,6801,6788,6792,6791,6802,6807,6794,6796,6809,6799,6790,6793,6816,6814,6808,6789,6798,6795,6800,6811,6803,6815,6813,6812,6817,6797]
assert len(set(ORD))==32
FONT=sorted(glob.glob('../_fontes/**/Poppins-Medium.ttf',recursive=True)+glob.glob('../*/fonts/Poppins*.ttf')+glob.glob('/usr/share/fonts/**/Poppins*edium.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True))[0]
def tira():
    x=np.arange(L)/L*2*np.pi; Y=np.arange(H)[:,None]
    s=np.zeros((H,L,3),np.float32); s[:]=(9,8,13)
    # base do filme com vazamento avermelhado nas bordas (como na referencia); periodico em L
    a=np.clip(.42+.32*np.sin(3*x+.6)+.26*np.sin(7*x+2),0,1); b=np.clip(.45+.33*np.sin(4*x+2.4)+.24*np.sin(9*x),0,1)
    top=np.exp(-Y/85.)*a[None]; bot=np.exp(-(H-1-Y)/95.)*b[None]
    s+=(top*.7+bot)[:,:,None]*np.array((10,20,105),np.float32)
    # fotos inteiras, sem cortar. O filme anda p/ a direita, entao a ordem na tira e invertida
    ims=[cv2.imread(f'midia/{n}.jpg') for n in ORD[::-1]]; ws=[round(FH*i.shape[1]/i.shape[0]) for i in ims]
    g=np.full(32,(L-sum(ws))//32); g[:(L-sum(ws))%32]+=1; print('vao',g.min(),g.max()); px=int(g[0])//2; pos=[]
    m=np.zeros((FH*4,1200*4),np.uint8)
    for im,w,k in zip(ims,ws,g):
        r=cv2.resize(im,(w,FH),interpolation=cv2.INTER_AREA).astype(np.float32); r+= .35*(r-cv2.GaussianBlur(r,(0,0),1.0))
        M=Image.new('L',(w*4,FH*4),0); ImageDraw.Draw(M).rounded_rectangle((2,2,w*4-3,FH*4-3),36,fill=255)
        al=np.asarray(M.resize((w,FH),Image.LANCZOS),np.float32)[:,:,None]/255
        s[FY:FY+FH,px:px+w]=s[FY:FY+FH,px:px+w]*(1-al)+r*al; pos.append((px,w)); px+=w+int(k)
    # furos retroiluminados
    P=128; T=Image.new('L',(P*4,H*4),0); d=ImageDraw.Draw(T)
    for y0 in (37,H-37-62): d.rounded_rectangle((32*4,y0*4,96*4,(y0+62)*4),13*4,fill=255)
    t=np.asarray(T.resize((P,H),Image.LANCZOS),np.float32)/255; hole=np.tile(t,(1,L//P))
    halo=np.tile(cv2.GaussianBlur(np.tile(t,(1,3)),(0,0),11)[:,P:2*P],(1,L//P)); faixa=np.ones((H,1),np.float32); faixa[FY:FY+FH]=0
    s+=(halo*faixa*.34)[:,:,None]*np.array((70,110,255),np.float32)
    s=s*(1-hole[:,:,None])+hole[:,:,None]*np.array((236,244,250),np.float32)
    # inscricoes de borda (sem marca de terceiros)
    T=Image.new('L',(L,H),0); d=ImageDraw.Draw(T); f=ImageFont.truetype(FONT,25)
    for i,(p,w) in enumerate(pos):
        n=32-i; c=p+w/2
        d.text((c,18),f'LAVÍNIA  15 ANOS' if n%2 else 'XV  LAVÍNIA',font=f,fill=255,anchor='mm')
        d.text((c-70,H-18),f'{n}',font=f,fill=255,anchor='mm'); d.polygon([(c-36,H-27),(c-36,H-9),(c-16,H-18)],fill=255)
        d.text((c+30,H-18),f'{n}A',font=f,fill=255,anchor='mm')
    t=np.asarray(T,np.float32)/255; t=t*.82+cv2.GaussianBlur(t,(0,0),5)*.5
    s+=t[:,:,None]*np.array((60,165,255),np.float32)
    s+=np.random.default_rng(3).normal(0,1.5,(H,L,1)).astype(np.float32)  # grao preso no filme (anda junto: nao gera pulsacao na compressao)
    return np.clip(s,0,255).astype(np.uint8)
S=tira(); S2=np.concatenate([S,S[:,:W]],1)
xx=np.linspace(-1,1,W,dtype=np.float32); vin=(1-.30*np.abs(xx)**5)[None,:,None]; VIN=np.repeat(np.repeat(vin,H,0),3,2).astype(np.float32)
hy,hx=np.mgrid[0:24,0:96].astype(np.float32); hx/=96; hy/=24
perfil=np.interp(np.arange(H),[0,60,FY,FY+40,FY+FH-40,FY+FH,H-60,H],[1,.8,.3,.12,.12,.3,.8,1]).astype(np.float32)[:,None]
rng=np.random.default_rng(3)
def quadro(f):
    x0=(-V*f-2088)%L  # quadro 0 = baloes 15 no centro
    im=S2[:,x0:x0+W].astype(np.float32); im*=VIN; w=2*np.pi*f/N
    # vazamento de luz lento, quase so nas bordas do filme
    l=np.zeros((24,96),np.float32)
    for k,c,a,sg in ((3,.15,.9,.16),(5,.85,.8,.13),(2,.5,.6,.2)):
        cx=c+.22*np.sin(k*w+c*9); l+=a*(.55+.45*np.sin((k+4)*w+c*5))*np.exp(-((hx-cx)/sg)**2)*(.35+.65*np.abs(hy*2-1))
    l=cv2.resize(l,(W,H),interpolation=cv2.INTER_CUBIC)*perfil
    im[:,:,2]+=l*88; im[:,:,1]+=l*32; im[:,:,0]+=l*6
    im+=.5
    return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]!='video':
        for t in sys.argv[1].split(','): cv2.imwrite(f'out/s_{t}.jpg',quadro(int(float(t)*FPS)%N),[1,93])
        sys.exit()
    K=4; pid=[]
    for k in range(K):
        p=os.fork()
        if p==0:
            e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-filter_complex','[0]scale=out_color_matrix=bt709:out_range=tv,split[a][b];[b]scale=1920:480:flags=area[c]',
              *sum([['-map',m,'-c:v','libx264','-threads','2','-preset','veryfast','-x264-params','keyint=360:ipratio=1.1:mbtree=0:qcomp=1:aq-mode=3','-crf',q,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'out/_{n}_{k}.mp4'] for m,q,n in (('[a]','12','filme'),('[c]','12','filme_leve1920'))],[])],stdin=subprocess.PIPE)
            for f in range(N*k//K,N*(k+1)//K):
                e.stdin.write(quadro(f).tobytes())
                if k==0 and f%120==0: print(f,'/',N//K,flush=True)
            e.stdin.close(); os._exit(e.wait())
        pid.append(p)
    ok=all([os.waitpid(p,0)[1]==0 for p in pid])
    for n in ('filme','filme_leve1920'):
        open('out/_l.txt','w').write(''.join(f"file '_{n}_{k}.mp4'\n" for k in range(K)))
        subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-i','out/_l.txt','-c','copy','-movflags','+faststart',f'out/{n}.mp4'])
    print('fim',ok)
