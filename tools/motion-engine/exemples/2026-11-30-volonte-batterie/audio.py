#!/usr/bin/env python3
"""Son original — « Ta volonté n'est pas une batterie » (Vohs et al. 2021). Synthèse procédurale, graine fixe. Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR=44100; DUR=13.0; N=int(SR*DUR); T=np.arange(N)/SR; R=np.random.default_rng(2021)
L=np.zeros(N); Rt=np.zeros(N)
def lp(x,f): return sosfilt(butter(2,f,'lowpass',fs=SR,output='sos'),x)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def ax(d): return np.arange(int(d*SR))/SR
def put(sig,t0,g=1.0,pan=0.0):
    i=int(round(t0*SR)); s=sig*g; s=s[:N-i]
    L[i:i+len(s)]+=s*(1-max(pan,0)); Rt[i:i+len(s)]+=s*(1+min(pan,0))
def bell(f,d=1.6,dec=3.0):
    x=ax(d); s=np.sin(2*np.pi*f*x)+0.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*4)
    return s*np.exp(-x*dec)*np.clip(x/0.003,0,1)
def whoosh(t0,d=0.5,g=0.06):
    x=ax(d); put(bp(R.standard_normal(len(x)),500,3000)*np.sin(np.pi*x/d)**2,t0,g)
def chord(fs,env):
    p=np.zeros(N)
    for f in fs:
        for det in (-0.4,0.4): p+=np.sin(2*np.pi*(f+det)*T+R.random()*6.28)
    return lp(p,900)*env
e1=sm(T/0.3)*(1-sm((T-6.4)/0.3)); e2=sm((T-6.4)/0.3)*(1-sm((T-12.7)/0.3))
pad=chord([110.0,164.81,220.0,261.63],e1)+chord([110.0,164.81,220.0,277.18,329.63],e2*1.2)
pad*=0.03; L+=pad; Rt+=np.roll(pad,350)
# bourdon électrique de la batterie, qui descend pendant la "décharge" puis remonte
lvl=np.ones(N); 
k=np.clip((T-3.3)/2.6,0,1); lvl=1-0.88*k*k*(3-2*k)
k2=np.clip((T-6.6)/1.4,0,1); lvl=np.where(T>6.6,0.12+0.85*k2*k2*(3-2*k2),lvl)
f=70+60*lvl; ph=2*np.cumsum(np.pi*f/SR)
hum=(np.sin(ph)+0.3*np.sin(3*ph))*0.05*np.clip(T/0.4,0,1)*(1-sm((T-9.0)/0.8))
L+=hum; Rt+=hum
for t0 in np.arange(0.0,12.6,0.5):
    x=ax(0.3); g=0.2 if (t0<3.3 or t0>6.5) else 0.12
    put(np.sin(2*np.pi*(52+60*np.exp(-x*25))*x)*np.exp(-x*10),t0,g)
for k_,fq in enumerate((659.25,783.99,987.77)): put(bell(fq,1.2,3),0.4+k_*0.18,0.05,-0.4+k_*0.4)
# décharge : notes descendantes
for k_,fq in enumerate((880,784,659,587,523,440)): put(bell(fq,0.6,6),3.4+k_*0.42,0.04,0.2)
# recharge : arpège montant
for k_,fq in enumerate((440,554.37,659.25,880,1108.7)): put(bell(fq,0.9,4),6.6+k_*0.22,0.05,-0.3+k_*0.15)
whoosh(8.7,0.6,0.08)
for k_ in range(30):
    x=ax(0.05); put(bp(R.standard_normal(len(x)),3000,8000)*np.exp(-x*90),8.9+R.random()*1.4,0.04,R.uniform(-0.6,0.6))
x=ax(1.2); put(np.sin(2*np.pi*(55+80*np.exp(-x*12))*x)*np.exp(-x*3),8.95,0.38)
whoosh(10.9,0.6,0.06)
for fq in (440.0,554.37,659.25,880.0): put(bell(fq,2.4,1.3),11.1,0.05)
mx=np.stack([L,Rt],1); mx=mx/(np.max(np.abs(mx))+1e-9)*0.89
fade=np.ones(N); fade[:int(0.02*SR)]=np.linspace(0,1,int(0.02*SR)); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR)); mx*=fade[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'audio.wav'
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx,-1,1)*32767).astype('<i2').tobytes())
print('ok',out)
