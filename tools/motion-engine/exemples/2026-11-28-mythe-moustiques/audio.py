#!/usr/bin/env python3
"""Son original — « Mythe ou science ? ép. 24 : les moustiques te préfèrent à ton voisin ? ».
Synthèse procédurale, graine fixe, sans voix ni musique sous droits. Usage : python3 audio.py sortie.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 44100; DUR = 24.0; N = int(SR * DUR); T = np.arange(N) / SR
R = np.random.default_rng(2424)
L = np.zeros(N); Rt = np.zeros(N)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ax(d): return np.arange(int(d * SR)) / SR
def put(sig, t0, g=1.0, pan=0.0):
    i = int(round(t0 * SR))
    if i >= N: return
    s = sig * g; s = s[:N - i]
    L[i:i + len(s)] += s * (1 - max(pan, 0)); Rt[i:i + len(s)] += s * (1 + min(pan, 0))
def bell(f, d=1.6, dec=3.0):
    x = ax(d)
    s = np.sin(2*np.pi*f*x) + 0.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*4) + 0.15*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*9)
    return s * np.exp(-x*dec) * np.clip(x/0.003, 0, 1)
def whoosh(t0, d=0.5, g=0.06, pan=0.0):
    x = ax(d); put(bp(R.standard_normal(len(x)), 500, 3000)*np.sin(np.pi*x/d)**2, t0, g, pan)
def moo(t0, d=1.3, f0=118, g=0.10, pan=0.0):
    x = ax(d); f = f0*(1+0.12*np.sin(np.pi*x/d)) - 18*(x/d)**2 + 1.5*np.sin(2*np.pi*5*x)
    ph = 2*np.pi*np.cumsum(f)/SR; saw = sum(np.sin(k*ph)/k for k in range(1, 14))
    v = bp(saw, 250, 900)*0.7 + lp(saw, 400)*0.5
    env = sm(x/0.15)*(1-sm((x-d+0.35)/0.35)); put(v*env, t0, g, pan)
# nuit tropicale : grillons + nappe
night = bp(R.standard_normal(N), 3500, 6000)*(0.5+0.5*np.sin(2*np.pi*14*T)**8)*0.02
L += night; Rt += np.roll(night, 900)
env = 0.35 + 0.3*sm((T-4.4)/1.0) + 0.4*sm((T-21.25)/0.3)*(1-sm((T-23.6)/0.4))
env *= 1 - 0.7*sm((T-2.55)/0.08)*(1-sm((T-3.8)/0.8))
pad = np.zeros(N)
for f, a in [(69.30, 1.0), (103.83, 0.55), (138.59, 0.45), (164.81, 0.3)]:
    for det in (-0.35, 0.35): pad += a*np.sin(2*np.pi*(f+det)*T + R.random()*6.28)
pad = lp(pad, 800)*env*0.04
L += pad; Rt += np.roll(pad, 400)
# bourdonnement de moustique (synthèse : dent de scie ≈ 550 Hz, vibrato, panoramique qui tourne)
def buzz(f0, g, pan_rate, ph):
    f = f0 + 25*np.sin(2*np.pi*3.1*T + ph) + 8*np.sin(2*np.pi*11*T)
    p = 2*np.pi*np.cumsum(f)/SR; s = sum(np.sin(k*p)/k for k in range(1, 8))
    s = bp(s, 400, 4000)
    pan = np.sin(2*np.pi*pan_rate*T + ph)
    return s*g*(1-np.clip(pan, 0, 1)), s*g*(1+np.clip(pan, -1, 0))
bzE = 0.9*sm((T-0.2)/0.6)*(1-sm((T-4.3)/0.3)) + 0.5*sm((T-9.4)/0.4)*(1-sm((T-13.3)/0.2)) \
    + 1.0*sm((T-14.4)/0.8)*(1-sm((T-17.9)/0.2)) + 0.6*sm((T-18.0)/0.3)*(1-sm((T-21.4)/0.5))
for f0, ph in [(540, 0.0), (585, 2.1), (610, 4.0)]:
    l, r = buzz(f0, 0.035, 0.23, ph); L += l*bzE; Rt += r*bzE
# tampon
x = ax(1.4); hit = np.sin(2*np.pi*(55+90*np.exp(-x*18))*x)*np.exp(-x*4.5) + 0.6*lp(R.standard_normal(len(x)), 2500)*np.exp(-x*22)
put(hit, 2.6, 0.5)
for k, f in enumerate((587.33, 698.46, 880.0, 1174.66)): put(bell(f, 1.3, 2.8), 2.62+k*0.12, 0.04, -0.45+k*0.3)
whoosh(4.35, 0.5, 0.07)
# olfactomètre : petits « tics » à chaque arrivée dans le tube
whoosh(8.95, 0.6, 0.06)
for t0 in np.linspace(9.6, 12.2, 26):
    y = ax(0.012); put(bp(R.standard_normal(len(y)), 2500, 6000)*np.exp(-y*500), t0, 0.05, -0.4)
put(bell(1174.66, 1.4, 2.5), 11.2, 0.045, 0.4)
# peau : le moustique descend
whoosh(13.35, 0.5, 0.06)
x = ax(1.6); f = 600 - 300*(x/1.6)**1.5; put(np.sin(2*np.pi*np.cumsum(f)/SR)*sm(x/0.2)*(1-sm((x-1.4)/0.2)), 16.0, 0.03)
put(bell(880.0, 1.2, 3), 17.5, 0.04)
# nuance
whoosh(17.9, 0.6, 0.05)
y = ax(0.12); put(np.sin(2*np.pi*(700+500*y/0.12)*y)*np.exp(-y*30), 19.4, 0.10)
for f in (293.66, 369.99, 440.0, 587.33): put(bell(f, 2.6, 1.2), 21.25, 0.06)
y = ax(0.12); put(np.sin(2*np.pi*(900+600*y/0.12)*y)*np.exp(-y*30), 21.6, 0.12)
mx = np.stack([L, Rt], 1); mx = mx/(np.max(np.abs(mx))+1e-9)*0.89
fade = np.ones(N); fade[:int(0.02*SR)] = np.linspace(0, 1, int(0.02*SR)); fade[-int(0.03*SR):] = np.linspace(1, 0, int(0.03*SR))
mx *= fade[:, None]
out = sys.argv[1] if len(sys.argv) > 1 else 'audio.wav'
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx, -1, 1)*32767).astype('<i2').tobytes())
print('ok', out, 'rms dBFS', round(20*np.log10(np.sqrt(np.mean(mx**2))+1e-9), 1))
