import numpy as np, cv2
from imwatermark import WatermarkEncoder, WatermarkDecoder
M='dwtDctSvd'
bgr=cv2.imread('clean.png')
def bits(s): return np.unpackbits(np.frombuffer(s.encode(),dtype=np.uint8)).astype(int)
own,atk=bits('IITP26'),bits('FAKE!!')
def enc(im,b): e=WatermarkEncoder(); e.set_watermark('bits',list(map(int,b))); return e.encode(im,M)
def dec(im): d=WatermarkDecoder('bits',48); return np.array(d.decode(im,M),dtype=int)
def txt(b): return np.packbits(b.astype(np.uint8)).tobytes().decode('latin-1')
wm=enc(bgr,own); re=enc(wm,atk); blur=cv2.GaussianBlur(wm,(0,0),2.0)
for n,im in [('clean',bgr),('wm',wm),('re',re),('blur',blur)]:
    d=dec(im); print(n,'own',(d==own).mean().round(3),'atk',(d==atk).mean().round(3),repr(txt(d)),'psnr vs clean',round(cv2.PSNR(bgr,im),1))
cv2.imwrite('wm.png',wm); cv2.imwrite('re.png',re); cv2.imwrite('blur.png',blur)
diff=np.clip(np.abs(re.astype(int)-wm.astype(int))*25,0,255).astype(np.uint8); cv2.imwrite('diff.png',255-diff)
print('max pixel change wm->re',np.abs(re.astype(int)-wm.astype(int)).max(), 'mean',np.abs(re.astype(int)-wm.astype(int)).mean().round(2))
