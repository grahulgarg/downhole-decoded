from art import *
import cv2
S=1080; a=np.zeros((S,S,4),np.uint8); s=cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)),cairo.FORMAT_RGB24,S,S,S*4); c=Ctx(s)
lin(c,0,0,0,S,['#2a1668','#7a2fb0','#ff5f7a']); c.paint(); rays(c,540,560,.3,'#ffffff',.10); glow(c,540,560,520,'#ffd27a',.55)
# everything stays inside the circle Instagram crops to
drop(c,540,610,270,1.0,'K',look=(.25,-.1),m=.55,smile=1,wide=1.12,arms=((-1.28,-.55),(1.28,-.55)),seed=1,tip=.05)
s.flush(); cv2.imwrite('downhole_decoded_profile.png',a[:,:,:3])
m=np.zeros((S,S),np.uint8); cv2.circle(m,(540,540),540,255,-1,cv2.LINE_AA); b=a[:,:,:3].copy(); b=(b*(m[...,None]/255.)+255*(1-m[...,None]/255.)).astype(np.uint8)
pv=np.full((540,820,3),255,np.uint8); pv[20:520,20:520]=cv2.resize(b,(500,500),interpolation=3); pv[60:210,580:730]=cv2.resize(b,(150,150),interpolation=3); pv[280:336,620:676]=cv2.resize(b,(56,56),interpolation=3); cv2.imwrite('pv.jpg',pv)
