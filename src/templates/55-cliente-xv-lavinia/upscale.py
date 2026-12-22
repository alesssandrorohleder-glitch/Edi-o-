# uso: python upscale.py RealESRGAN_x4plus.pth  -> midia/<arte>_2x.png (x4 da IA reduzido p/ 2x)
import sys,torch,numpy as np,cv2
from spandrel import ModelLoader
m=ModelLoader(device='cpu').load_from_file(sys.argv[1]).model.eval()
for n in ('faixa','painel'):
    a=cv2.imread(f'midia/{n}.jpg'); H,W=a.shape[:2]; T,P=320,20; out=np.zeros((H*4,W*4,3),np.float32)
    for y in range(0,H,T):
        for x in range(0,W,T):
            y0,x0=max(0,y-P),max(0,x-P); y1,x1=min(H,y+T+P),min(W,x+T+P)
            t=torch.from_numpy(a[y0:y1,x0:x1,::-1].copy()).permute(2,0,1)[None].float()/255
            with torch.inference_mode(): o=m(t)[0].permute(1,2,0).numpy()
            h,w=min(T,H-y),min(W-x,T); oy,ox=(y-y0)*4,(x-x0)*4
            out[y*4:(y+h)*4,x*4:(x+w)*4]=o[oy:oy+h*4,ox:ox+w*4]
    out=cv2.resize(out,(W*2,H*2),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'midia/{n}_2x.png',np.clip(out[:,:,::-1]*255,0,255).astype(np.uint8)); print(n,'ok',flush=True)
