#!/usr/bin/env python3
"""Son original — « Les cheveux poussent après la mort ? » (Vreeman & Carroll, BMJ 2007). Synthèse procédurale, graine fixe. Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR=44100; DUR=13.0; N=int(SR*DUR); T=np.arange(N)/SR; R=np.random.default_rng(2607)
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
    return lp(p,1000)*env
e1=sm(T/0.3)*(1-sm((T-6.3)/0.3)); e2=sm((T-6.3)/0.3)*(1-sm((T-12.7)/0.3))
pad=chord([146.83,220.0,261.63,349.23],e1)+chord([146.83,220.0,293.66,369.99,440.0],e2*1.25)
pad*=0.03; L+=pad; Rt+=np.roll(pad,350)
for t0 in np.arange(0.0,12.6,0.5):
    x=ax(0.3); put(np.sin(2*np.pi*(52+60*np.exp(-x*25))*x)*np.exp(-x*10),t0,0.18)
# hook : tic d'horloge + note suspendue
for k in range(12):
    put(bell(1760 if k%2 else 1318.5,0.12,40),0.1+k*0.25,0.02,-0.4 if k%2 else 0.4)
# dessèchement : souffle filtré descendant + glissando grave
x=ax(2.8); put(lp(R.standard_normal(len(x)),900)*np.sin(np.pi*x/2.8)**2,3.2,0.05)
f=330-150*sm(x/2.8); put(np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*x/2.8)**2,3.2,0.05)
whoosh(5.9,0.5,0.07)
for k_,fq in enumerate((440.0,554.37,659.25)): put(bell(fq,1.2,3),6.3+k_*0.18,0.04)
# tampon MYTHE
x=ax(1.2); put(np.sin(2*np.pi*(50+90*np.exp(-x*14))*x)*np.exp(-x*3),8.0,0.4)
put(bp(R.standard_normal(int(0.12*SR)),200,2500)*np.exp(-ax(0.12)*30),8.0,0.12)
whoosh(9.8,0.6,0.06)
for fq in (293.66,440.0,587.33,739.99): put(bell(fq,2.4,1.3),10.0,0.05)
mx=np.stack([L,Rt],1); mx=mx/(np.max(np.abs(mx))+1e-9)*0.89
fade=np.ones(N); fade[:int(0.02*SR)]=np.linspace(0,1,int(0.02*SR)); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR)); mx*=fade[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'audio.wav'
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx,-1,1)*32767).astype('<i2').tobytes())
print('ok',out)
