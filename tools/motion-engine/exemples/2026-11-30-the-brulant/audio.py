#!/usr/bin/env python3
"""Son original — « Thé brûlant » (CIRC 2016, Islami et al.). Synthèse procédurale, graine fixe. Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR=44100; DUR=13.0; N=int(SR*DUR); T=np.arange(N)/SR; R=np.random.default_rng(65)
L=np.zeros(N); Rt=np.zeros(N)
def lp(x,f): return sosfilt(butter(2,f,'lowpass',fs=SR,output='sos'),x)
def bp(x,lo,hi): return sosfilt(butter(2,[lo,hi],'bandpass',fs=SR,output='sos'),x)
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def lin(t,a,b): return np.clip((t-a)/(b-a),0,1)
def ax(d): return np.arange(int(d*SR))/SR
def put(sig,t0,g=1.0,pan=0.0):
    i=int(round(t0*SR)); s=sig*g; s=s[:N-i]
    L[i:i+len(s)]+=s*(1-max(pan,0)); Rt[i:i+len(s)]+=s*(1+min(pan,0))
def bell(f,d=1.6,dec=3.0):
    x=ax(d); s=np.sin(2*np.pi*f*x)+0.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*4)
    return s*np.exp(-x*dec)*np.clip(x/0.003,0,1)
def whoosh(t0,d=0.5,g=0.06):
    x=ax(d); put(bp(R.standard_normal(len(x)),500,3000)*np.sin(np.pi*x/d)**2,t0,g)
# vapeur / frémissement (0 -> 10 s), puis refroidissement
wenv=sm(lin(T,0.0,0.4))*(1-0.8*sm(lin(T,9.8,12.0)))
steam=(bp(R.standard_normal(N),1800,8000)*0.03+bp(R.standard_normal(N),150,600)*0.02)*wenv*(1+0.2*np.sin(2*np.pi*0.7*T))
L+=steam; Rt+=np.roll(steam,500)
# bulles graves pendant le flux (6,4 -> 9,8 s)
for k in range(60):
    t0=6.4+R.random()*3.3; f=120+R.random()*260; x=ax(0.12)
    put(np.sin(2*np.pi*(f+f*0.8*np.exp(-x*40))*x)*np.exp(-x*30),t0,0.06+R.random()*0.05,R.uniform(-0.5,0.5))
# nappe tendue (mineur) puis résolution
def chord(fs,env):
    p=np.zeros(N)
    for f in fs:
        for det in (-0.6,0.6): p+=np.sin(2*np.pi*(f+det)*T+R.random()*6.28)
    return lp(p,900)*env
e1=sm(T/0.4)*(1-sm((T-9.8)/0.4)); e2=sm((T-10.0)/0.6)*(1-sm((T-12.7)/0.3))
pad=chord([110.0,130.81,155.56,196.0],e1)*0.026+chord([87.31,130.81,174.61,220.0,261.63],e2)*0.032
L+=pad; Rt+=np.roll(pad,400)
# pulsation basse sur les chiffres
for t0 in (3.35,6.65):
    x=ax(0.4); put(np.sin(2*np.pi*(48+50*np.exp(-x*25))*x)*np.exp(-x*9),t0,0.5)
whoosh(3.1,0.5,0.06); whoosh(6.5,0.6,0.07); whoosh(9.6,0.8,0.05)
for f in (349.23,440.0,523.25,698.46): put(bell(f,2.6,1.2),10.7,0.045)
mx=np.stack([L,Rt],1); mx=mx/(np.max(np.abs(mx))+1e-9)*0.89
fade=np.ones(N); fade[:int(0.02*SR)]=np.linspace(0,1,int(0.02*SR)); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR)); mx*=fade[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'audio.wav'
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx,-1,1)*32767).astype('<i2').tobytes())
print('ok',out)
