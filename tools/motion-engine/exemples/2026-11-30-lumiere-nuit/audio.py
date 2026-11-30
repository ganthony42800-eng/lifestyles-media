#!/usr/bin/env python3
"""Son original — « Lumière allumée la nuit » (Mason et al., PNAS 2022). Synthèse procédurale, graine fixe.
Battements de cœur synchronisés sur l'ECG de la scène (0,95 Hz -> 1,6 Hz -> calme). Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR=44100; DUR=13.0; N=int(SR*DUR); T=np.arange(N)/SR; R=np.random.default_rng(2022)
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
def thump(f=55):
    x=ax(0.22); return np.sin(2*np.pi*(f+40*np.exp(-x*30))*x)*np.exp(-x*16)
# battements : même intégrale de phase que la scène (pic R à phase 0,40)
dt=1/120; ph=0; s=0; last=-1
on=lambda u: sm(lin(u,0.8,2.6))*(1-sm(lin(u,9.8,11.2)))
while s<DUR-0.3:
    rate=0.95+(1.6-0.95)*on(s); nph=ph+dt*rate
    k=np.floor(nph-0.40)
    if k>last and s>0.3:
        last=k; g=0.5+0.25*on(s)
        put(thump(52),s,g); put(thump(64),s+0.17/rate*1.0,g*0.55)
    ph=nph; s+=dt
# bourdonnement d'ampoule (allumée 0,15 -> 9,6 s)
lampenv=sm(lin(T,0.15,0.6))*(1-sm(lin(T,9.6,10.2)))
hum=(np.sin(2*np.pi*100*T)*0.5+np.sin(2*np.pi*200*T)*0.25)*lampenv*0.012+bp(R.standard_normal(N),2500,6000)*lampenv*0.004
L+=hum; Rt+=hum
# nappe : tendue sous la lumière, apaisée après extinction
def chord(fs,env):
    p=np.zeros(N)
    for f in fs:
        for det in (-0.5,0.5): p+=np.sin(2*np.pi*(f+det)*T+R.random()*6.28)
    return lp(p,900)*env
e1=sm(T/0.4)*(1-sm((T-9.6)/0.4)); e2=sm((T-9.8)/0.6)*(1-sm((T-12.7)/0.3))
pad=chord([110.0,130.81,164.81,207.65],e1)*0.028+chord([87.31,130.81,174.61,220.0,261.63],e2)*0.034
L+=pad; Rt+=np.roll(pad,400)
# déclic d'interrupteur à l'allumage et à l'extinction
for t0 in (0.12,9.58):
    x=ax(0.05); put(bp(R.standard_normal(len(x)),1500,7000)*np.exp(-x*120),t0,0.25)
whoosh(3.1,0.5,0.06); whoosh(6.7,0.6,0.07)
for k,f in enumerate((659.25,523.25,440.0)): put(bell(f,1.0,3.5),7.0+k*0.2,0.04,[-0.4,0,0.4][k])
whoosh(9.9,0.8,0.05)
for f in (349.23,440.0,523.25,698.46): put(bell(f,2.6,1.2),10.4,0.045)
mx=np.stack([L,Rt],1); mx=mx/(np.max(np.abs(mx))+1e-9)*0.89
fade=np.ones(N); fade[:int(0.02*SR)]=np.linspace(0,1,int(0.02*SR)); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR)); mx*=fade[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'audio.wav'
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx,-1,1)*32767).astype('<i2').tobytes())
print('ok',out)
