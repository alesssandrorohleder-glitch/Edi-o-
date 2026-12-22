# separa as camadas: fundo roxo limpo (LaMa) + prata das flores/moldura + nome (com sombra propria)
# uso: python preparar.py lama.onnx
import sys,numpy as np,cv2,onnxruntime as ort
L=ort.InferenceSession(sys.argv[1],providers=['CPUExecutionProvider']) if len(sys.argv)>1 else None
# caixas do nome (coords da imagem original): XV, Lavinia, divisor
CFG={'faixa':dict(nome=(730,27,1040,216),div=(738,213,1034,257),ycut=17),
     'painel':dict(nome=(562,80,1195,530),div=(585,520,1188,594),ycut=0)}
def lama(im,mask):
    H,W=im.shape[:2]; a=cv2.resize(im,(512,512),interpolation=cv2.INTER_AREA); m=(cv2.resize(mask,(512,512),interpolation=cv2.INTER_LINEAR)>8).astype(np.float32)
    x=a[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255
    o=L.run(None,{L.get_inputs()[0].name:x,L.get_inputs()[1].name:m[None,None]})[0][0].transpose(1,2,0)[:,:,::-1]
    if o.max()<2:o=o*255
    return cv2.resize(np.clip(o,0,255).astype(np.uint8).copy(),(W,H),interpolation=cv2.INTER_CUBIC)
for n,c in CFG.items():
    im=cv2.imread(f'midia/{n}_2x.png'); H,W=im.shape[:2]
    if c['ycut']: # tira a tarja branca do topo do arquivo
        y=c['ycut']*2; im[:y]=im[y:y+1]
        im[:y]=cv2.GaussianBlur(im[:y],(0,0),14)
    f=im.astype(np.float32); mx=f.max(2); mn=f.min(2); g=f[:,:,1]
    # roxo tem verde ~0; prata tem verde alto
    key=np.clip((g-38)/50,0,1)*np.clip((g/(mx+1)-.52)/.16,0,1)  # rosa/roxo claro nao conta
    if c['ycut']: key[:c['ycut']*2-2]=0
    # descarta brilhinhos soltos (componentes pequenos)
    b=(key>.35).astype(np.uint8); k,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8)
    keep=np.zeros(k,np.uint8)
    S=H/ (1228 if n=='painel' else 520)
    x0,y0,x1,y1=[v*2 for v in c['nome']]; d0,e0,d1,e1=[v*2 for v in c['div']]
    cw,ch=(780,H) if n=='painel' else (590,H)
    from scipy import ndimage as nd
    cinza=nd.mean(g/(mx+1),lab,np.arange(k))
    for i in range(1,k):
        x,y,w,h,a=st[i]; cx,cy=x+w/2,y+h/2
        if cinza[i]<.8: continue  # reflexo rosa do cetim, nao e prata
        innome=x0<cx<x1 and y0<cy<y1; indiv=d0<cx<d1 and e0<cy<e1
        lim=60 if (innome or indiv) else 230
        if a>lim or w>200: keep[i]=1
    core=keep[lab]
    cl=lambda q:cv2.morphologyEx(core,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(q,q)))
    c13,c5=cl(13),cl(5); core=c13 if n=='painel' else np.where((np.arange(W)>700)&(np.arange(W)<W-700),c5,c13).astype(np.uint8)
    # preenche buracos pequenos (nervuras escuras das petalas)
    inv=(1-core).astype(np.uint8); k2,l2,s2,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
    sat=(mx-mn)
    for i in range(1,k2):
        
        if s2[i][4]<2600:
            xx,yy=s2[i][0]+s2[i][2]/2,s2[i][1]+s2[i][3]/2
            if s2[i][4]<(70 if x0<xx<x1 and y0<yy<y1 else 2600 if n=='painel' else 1500): core[l2==i]=1
    near=cv2.dilate(core,np.ones((3,3),np.uint8))
    al=np.maximum(cv2.GaussianBlur(core.astype(np.float32),(0,0),1.0),key*near); al=np.clip(al,0,1)
    # masks do nome / divisor / resto
    nm=np.zeros((H,W),np.float32); nm[y0:y1,x0:x1]=1
    dv=np.zeros((H,W),np.float32); dv[e0:e1,d0:d1]=1; nm*=1-dv
    if n=='faixa': pass
    # fundo limpo
    if L is not None:
        mask=cv2.dilate((al>.05).astype(np.uint8)*255,np.ones((23,23),np.uint8))
        # sombra em volta do nome tambem sai
        ns=cv2.dilate(((al*np.clip(nm+dv,0,1))>.05).astype(np.uint8)*255,np.ones((61,61),np.uint8)); mask=np.maximum(mask,ns)
        if c['ycut']: mask[:c['ycut']*2+8]=255
        bg=im.copy()
        # 1a passada global (encolhido), 2a em janelas quadradas p/ detalhe
        out=np.zeros((H,W,3),np.float32); ww=np.zeros((H,W,1),np.float32); T=H if n=='painel' else H
        T=min(H,1228); st_=T//2; xs=list(range(0,W-T,st_))+[W-T]
        for x in xs:
            o=lama(im[:T,x:x+T],mask[:T,x:x+T]).astype(np.float32)
            win=np.minimum(np.arange(T)+1,np.arange(T)[::-1]+1).astype(np.float32)
            if x==0: win[:T//2]=win.max()
            if x==W-T: win[T//2:]=win.max()
            win=win[None,:,None]; out[:T,x:x+T]+=o*win; ww[:T,x:x+T]+=win
        o=out/ww; ms=cv2.GaussianBlur(mask,(0,0),5)[:,:,None]/255.; ms=np.maximum(ms,(mask>0)[:,:,None])
        bg=(im*(1-ms)+o*ms)
        # restos cinza que a IA inventar viram roxo: limita o verde
        bb=bg[:,:,0]; bg[:,:,1]=np.where(mask>0,np.minimum(bg[:,:,1],bb*.45),bg[:,:,1])
        sm=cv2.GaussianBlur(bg.astype(np.float32),(0,0),9); e=cv2.GaussianBlur(mask.astype(np.float32)/255,(0,0),9)[:,:,None]; bg=bg*(1-e)+sm*e
        cv2.imwrite(f'midia/{n}_fundo.png',np.clip(bg,0,255).astype(np.uint8))
    a8=(al*255).astype(np.uint8)
    for nome,m in (('nome',nm),('div',dv),('flores',1-np.clip(nm+dv,0,1))):
        cv2.imwrite(f'midia/{n}_{nome}.png',np.dstack([im,(al*m*255).astype(np.uint8)]))
    chk=np.full((H,W,3),(60,120,40),np.float32); chk=chk*(1-al[:,:,None])+im*al[:,:,None]
    cv2.imwrite(f'midia/../out/chk_{n}.png',chk)
    print(n,H,W)
