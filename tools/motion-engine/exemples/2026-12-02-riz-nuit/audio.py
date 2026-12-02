#!/usr/bin/env python3
"""Son original — « Riz laissé la nuit » (NHS / FSA). Synthèse procédurale, graine fixe. Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR=44100; DUR=14.0; N=int(SR*DUR); T=np.arange(N)/SR; R=np.random.default_rng(1202)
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
# tic-tac d'horloge qui accélère (le temps passe), puis s'arrête au rembobinage
t=0.3; k=0
while t<9.3:
    x=ax(0.03); f=2400 if k%2==0 else 1900
    put(bp(R.standard_normal(len(x)),f-400,f+400)*np.exp(-x*180),t,0.22,0.3 if k%2 else -0.3)
    t+=max(0.12,0.5-0.045*t); k+=1
# nappe : tension croissante (mineur), puis résolution majeure à 9,6 s
def chord(fs,env):
    p=np.zeros(N)
    for f in fs:
        for det in (-0.6,0.6): p+=np.sin(2*np.pi*(f+det)*T+R.random()*6.28)
    return lp(p,900)*env
e1=sm(T/0.5)*(1-sm((T-9.3)/0.4)); e2=sm((T-9.6)/0.6)*(1-sm((T-13.7)/0.3))
pad=chord([110.0,130.81,164.81],e1)*(0.018+0.02*lin(T,3,9))+chord([87.31,130.81,174.61,220.0,261.63],e2)*0.03
L+=pad; Rt+=np.roll(pad,400)
# grésillement rouge (toxines) 6,4 -> 9,4
senv=sm(lin(T,6.0,6.8))*(1-sm(lin(T,9.2,9.5)))
crk=bp(R.standard_normal(N),1800,7000)*(R.random(N)<0.015)*0.5
L+=crk*senv*0.6; Rt+=np.roll(crk,500)*senv*0.6
# flamme du réchauffage 7,4 -> 9,3 (souffle grave)
fenv=sm(lin(T,7.4,7.9))*(1-sm(lin(T,9.0,9.4)))
fl=bp(R.standard_normal(N),120,900)*0.09*fenv
L+=fl; Rt+=np.roll(fl,200)
# pulsations sur les mots-clés
for t0 in (3.35,6.55):
    x=ax(0.4); put(np.sin(2*np.pi*(48+50*np.exp(-x*25))*x)*np.exp(-x*9),t0,0.5)
# rembobinage : balayage descendant
x=ax(0.9); put(np.sin(2*np.pi*(1400*np.exp(-x*3)+200)*x)*np.sin(np.pi*x/0.9)**2*0.08,9.4,1.0)
whoosh(3.1,0.5,0.06); whoosh(6.3,0.6,0.07); whoosh(10.2,0.8,0.05)
for f in (392.0,493.88,587.33,783.99): put(bell(f,2.6,1.2),10.4,0.045)
mx=np.stack([L,Rt],1); mx=mx/(np.max(np.abs(mx))+1e-9)*0.89
fade=np.ones(N); fade[:int(0.02*SR)]=np.linspace(0,1,int(0.02*SR)); fade[-int(0.3*SR):]=np.linspace(1,0,int(0.3*SR)); mx*=fade[:,None]
out=sys.argv[1] if len(sys.argv)>1 else 'audio.wav'
with wave.open(out,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx,-1,1)*32767).astype('<i2').tobytes())
print('ok',out)
