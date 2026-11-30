#!/usr/bin/env python3
"""Son original — « Ton pire scénario est encore trop optimiste » (Buehler 1994). Synthèse procédurale, graine fixe. Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR=44100; DUR=13.0; N=int(SR*DUR); T=np.arange(N)/SR; R=np.random.default_rng(1994)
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
# pulsation de photocopieuse (scan) : bruit filtré rythmé
scanenv=0.5+0.5*np.sin(2*np.pi*0.9*T)**8
hum=bp(R.standard_normal(N),900,2200)*scanenv*0.010
L+=hum; Rt+=np.roll(hum,600)
# nappe : accord tendu (0-7 s) -> mineur (7-9.8) -> majeur lumineux (9.8-13)
def chord(fs,env):
    p=np.zeros(N)
    for f in fs:
        for det in (-0.4,0.4): p+=np.sin(2*np.pi*(f+det)*T+R.random()*6.28)
    return lp(p,900)*env
e1=sm(T/0.3)*(1-sm((T-7.0)/0.4)); e2=sm((T-7.0)/0.4)*(1-sm((T-9.8)/0.3)); e3=sm((T-9.8)/0.3)*(1-sm((T-12.7)/0.3))
pad=chord([98.0,146.83,196.0,233.08],e1)+chord([87.31,130.81,174.61,207.65],e2)+chord([98.0,146.83,196.0,246.94,293.66],e3*1.2)
pad*=0.03; L+=pad; Rt+=np.roll(pad,350)
# pulse basse
for t0 in np.arange(0.0,12.6,0.5):
    x=ax(0.3); put(np.sin(2*np.pi*(52+60*np.exp(-x*25))*x)*np.exp(-x*10),t0,0.22 if t0<9.8 else 0.26)
# accents
for k,f in enumerate((587.33,739.99,880.0)): put(bell(f,1.2,3),0.4+k*0.18,0.05,-0.4+k*0.4)
for td in np.linspace(0.35,8.95,56):
    x=ax(0.04); put(bp(R.standard_normal(len(x)),2500,6000)*np.exp(-x*120),td,0.05,R.uniform(-0.3,0.3))
put(bell(1046.5,1.6,2.2),5.6,0.07)
put(bell(830.61,1.6,2.2),7.8,0.07)
whoosh(8.5,0.5,0.07)
x=ax(1.2); put(np.sin(2*np.pi*(55+80*np.exp(-x*12))*x)*np.exp(-x*3),9.0,0.4)
put(bell(415.3,2.0,1.8),9.02,0.06)
whoosh(10.9,0.6,0.06)
for f in (392.0,493.88,587.33,783.99): put(bell(f,2.4,1.3),11.1,0.05)
mx=np.stack([L,Rt],1); mx=mx/(np.max(np.abs(mx))+1e-9)*0.89
fade=np.ones(N); fade[:int(0.02*SR)]=np.linspace(0,1,int(0.02*SR)); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR)); mx*=fade[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'audio.wav'
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx,-1,1)*32767).astype('<i2').tobytes())
print('ok',out)
