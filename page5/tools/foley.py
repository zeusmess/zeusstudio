"""Original stereo Foley only. No speech, score or commercial samples."""
import json, sys, os, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
root=Path(os.environ['WORK'])
slug=sys.argv[1]
episode=json.loads((Path(__file__).resolve().parents[1]/'episodes'/f'{slug}.json').read_text())
sr=48000
duration=int(episode['duration'])+5
out=np.zeros((int(duration*sr),2),dtype='f')
rng=np.random.default_rng(801+episode['episode'])
def mix(t,s,gain,pan=0):
    i=max(0,int(t*sr));n=min(len(s),len(out)-i)
    if n<=0:return
    out[i:i+n,0]+=s[:n]*gain*(.5-.4*pan)**.5
    out[i:i+n,1]+=s[:n]*gain*(.5+.4*pan)**.5
def tone(t,f,d,gain,pan=0,end=None,decay=4):
    u=np.arange(int(sr*d))/sr
    q=f if end is None else f+(end-f)*u/(2*d)
    s=np.sin(2*np.pi*u*q)*np.exp(-decay*u/d)*np.minimum(1,u*500)*np.minimum(1,(d-u)*85)
    mix(t,s,gain,pan)
def noise(t,d,f0,f1,gain,pan=0,attack=.01,sustain=False):
    u=np.arange(int(sr*d))/sr
    a=sosfilt(butter(2,[f0,f1],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(len(u)))
    a/=max(.0001,np.std(a))
    env=np.sin(np.pi*u/d)**.55 if sustain else np.minimum(1,u/attack)*np.exp(-4*u/d)*np.minimum(1,(d-u)*80)
    mix(t,a*env,gain,pan)
def bell(t,f,gain=.26):
    for factor,k in [(1,1),(2.73,.34),(4.85,.14)]:tone(t,f*factor,1.05,gain*k)
def paper(t):
    for i in range(9):noise(t+.034*i,.13,1300+70*i,7100,.028,pan=i*.09-.45,attack=.022)
def click(t):
    noise(t,.085,500,7500,.063);tone(t,1160,.12,.18,end=630)
def step(t):
    for i in range(4):
        s=t+i*.36
        noise(s,.22,75,345,.11,i*.38-.65);noise(s+.043,.18,1600,5400,.026)
        tone(s,161,.17,.18,end=61)
def birds(t):
    for i in range(4):
        tone(t+i*.31,1960+187*i,.19,.043,-.4,3400,1.7)
        tone(t+i*.31+.12,3110,.13,.029,.4,2020)
def foley(t,kind,d):
    if kind=='street': step(t);birds(t+1.22)
    if kind=='birds':birds(t);birds(t+2.6)
    if kind=='step':step(t)
    if kind=='cup':
        for dt in (0,.085):
            bell(t+dt,1387+dt*330,.16);tone(t+dt,330,.14,.24,end=180)
        noise(t,.22,450,1300,.055)
    if kind=='keys':
        for j in range(7):bell(t+j*.075,rng.uniform(1950,3090),.085)
    if kind=='coins':
        for n in range(5):
            bell(t+n*.17,1850+n*95,.14);click(t+n*.17)
    if kind=='tick':
        for j in range(int(d)):tone(t+j,1050 if j%2 else 785,.09,.19,end=605);noise(t+j,.08,1500,4800,.06)
    if kind in ['cloth','iron','wind']:
        noise(t,1.6,80,980 if kind!='iron' else 6700,.052,sustain=True)
        if kind=='iron':noise(t+.42,.96,3200,9200,.029)
    if kind=='hit':
        tone(t+.36,125,2,.46,end=21);noise(t+.38,1.8,55,485,.118)
        for i in range(12):noise(t+.45+.1*i,.2,250+i*117,4500,.04)
    if kind=='paper':paper(t);paper(t+1.38)
    if kind=='pen':
        for i in range(16):noise(t+.119*i,.094,1000+rng.uniform(0,2400),5500,.014+i%4*.005,.4-i*.055,attack=.015)
    if kind in ('ring','dial'):
        if kind=='dial':
            for j,f in enumerate([1336,1209,1477,1336,1477,1209]):
                for k in [f,770+j%3*83]:tone(t+.125*j,k,.09,.084,decay=.28)
        else:
            for i in [0,1.56]:
                for k in [429,481]:tone(t+i,k,.83,.099,decay=.4)
    if kind=='phone':click(t);tone(t+.09,620,.1,.067,end=420)
    if kind=='purr':
        u=np.arange(int(sr*(d-.46)))/sr
        carrier=np.sin(2*np.pi*97*u+np.sin(2*np.pi*25*u))+.37*np.sin(2*np.pi*193*u)
        mix(t,carrier*(.58+.42*np.cos(2*np.pi*24*u))*(.58+.42*np.sin(5*u))*np.sin(u*np.pi/u[-1]),.18)
    if kind=='rain':
        noise(t,d,900,8200,.039,sustain=True)
        for j in range(64):
            tone(t+rng.uniform(0,d-.1),rng.uniform(620,1350),.06,.034,rng.uniform(-1,1),end=287)
    if kind in ('blip','ding'):
        tone(t,458,.27,.17,end=804);bell(t+.08,1255,.14)
for i,shot in enumerate(episode['shots']):
    a=shot['t'];b=episode['shots'][i+1]['t'] if i+1<len(episode['shots']) else duration-5
    if i and (shot['bg']!=episode['shots'][i-1]['bg'] or shot['action']=='teaser'):
        noise(a-.27,.54,143,1880,.053,sustain=True)
        tone(a,145,.34,.17,end=56)
    foley(a+.29,shot['sfx'],b-a)
for i in range(0,duration,5):
    noise(i,6,100,600,.008,-.65,sustain=True);noise(i,6,380,1450,.004,.62,sustain=True)
bell(duration-4.77,974,.23);tone(duration-4.75,325,.55,.22,end=577)
for sec,scale in [(.056,.18),(.133,.095),(.232,.043)]:
    n=int(sec*sr);out[n:]+=scale*out[:-n,::-1]
out=np.tanh(out*1.66);out[-sr:]*=np.linspace(1,0,sr)[:,None]
with wave.open(str(root/slug/'sfx.wav'),'wb') as w:
    w.setparams((2,2,sr,0,'NONE','NONE'));w.writeframes((out*31000).astype('<i2').tobytes())
