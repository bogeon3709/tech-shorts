import numpy as np,wave
sr=48000;D=12.0;n=int(sr*D);t=np.arange(n)/sr;r=np.random.default_rng(3)
def band(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);return np.fft.irfft(F,len(x))
W=r.normal(size=(2,n));cut=4.35 # 블록→실사 무렵
rs=np.clip((t-3.9)/.9,0,1);rs=rs*rs*(3-2*rs)
rain=np.stack([band(w,900,9000) for w in W]);rain/=rain.std();tire=np.stack([band(w,180,1400) for w in r.normal(size=(2,n))]);tire/=tire.std()
shots=np.array([0,54,90,168,216,252,306,360])/30
gear=np.interp(t,[0,1.8,3,5.6,7.2,8.4,10.2,12],[62,74,70,86,78,84,92,104]);ph=2*np.pi*np.cumsum(gear)/sr
eng=sum(a*np.sin(k*ph+.3*np.sin(ph*.5)+k) for k,a in ((.5,.5),(1,1),(1.5,.45),(2,.6),(3,.3),(4,.18),(6,.08)));eng=np.tanh(eng*.9)
lvl=np.select([t<shots[i] for i in range(1,8)],[.55,.9,.7,.85,.9,.85,.6],.6);k=int(.04*sr);lvl=np.convolve(np.pad(lvl,(k//2,k-k//2-1),'edge'),np.ones(k)/k,'valid')
x=.055*eng*lvl*(.35+.65*rs)+.020*rain*rs+.030*tire*lvl*(.15+.85*rs)
wh=np.exp(-((t-4.45)/.28)**2);x+=.10*band(r.normal(size=n),300,5000)/.3*wh*.35
th=np.where(t>4.5,np.exp(-(t-4.5)*4.5),0)*np.sin(2*np.pi*(46*t));x+=.28*th
p=np.where((t>0.05)&(t<1.4),np.exp(-((t-.32)/.22)**2),0);x+=.05*band(r.normal(size=n),200,2500)/.2*p
x*=np.minimum(1,t/.05)*np.minimum(1,(D-t)/.6);x*=.8/np.abs(x).max()
w=wave.open('snd.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x.T*32767).astype('<i2').tobytes())
