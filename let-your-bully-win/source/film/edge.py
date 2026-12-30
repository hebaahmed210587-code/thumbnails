import sys,subprocess,numpy as np
f=sys.argv[1];W,H=480,270
for name,crop in(('top','crop=1920:2:0:0'),('bottom','crop=1920:2:0:1078'),('left','crop=2:1080:0:0'),('right','crop=2:1080:1918:0')):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',crop+',scale=16:2:flags=area' if name in('top','bottom') else crop+',scale=2:16:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout,'u1').reshape(-1,32)
    b=np.where(a.max(1)<6)[0];print(f,name,len(b),b[:12])
