"""Composes and renders the invitation's music (piano, oud, quiet strings).
Original melody, no samples.  python3 make_music.py out.wav"""
import sys, wave
import numpy as np
SR=44100; BPM=63; B=60/BPM; BARS=24
rng=np.random.default_rng(7)
L=int((BARS*4*B+6)*SR); dry=np.zeros((L,2)); 
hz=lambda m:440*2**((m-69)/12)
def add(x,t,pan,g):
    i=int(t*SR); x=x[:L-i]; a=(pan+1)*np.pi/4
    dry[i:i+len(x),0]+=x*g*np.cos(a); dry[i:i+len(x),1]+=x*g*np.sin(a)
def piano(m,v,d):
    f=hz(m); n=int((d+2.2)*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for k in range(1,11):
        fk=f*k*np.sqrt(1+.0004*k*k)
        if fk>9000: break
        a=np.exp(-(k-1)*(.95-.35*v))/k**.4; dec=(.55+f/700)*(1+.35*k)
        for det in(-.35,.35): x+=a*.5*np.exp(-t*dec)*np.sin(2*np.pi*(fk+det*.4)*t+rng.random()*.6)
    x*=np.minimum(1,t/.008); r=np.clip((d+2.0-t)/1.6,0,1); return x*r*v
def oud(m,v,d):
    f=hz(m); p=SR/f; N=int(p); n=int((d+1.4)*SR)
    b=rng.uniform(-1,1,N)
    for _ in range(3): b=.5*(b+np.roll(b,1))
    k=max(1,int(N*.17)); b=b-np.roll(b,k); b/=np.abs(b).max()+1e-9
    # Karplus-Strong, one period at a time
    out=[]; damp=.991
    for _ in range(n//N+2):
        out.append(b); b=damp*(.5*b+.5*np.roll(b,1))
    x=np.concatenate(out); ratio=(N+.5)/p
    x=np.interp(np.arange(n)*ratio,np.arange(len(x)),x)
    t=np.arange(n)/SR; thump=np.sin(2*np.pi*105*t)*np.exp(-t*38)*.35
    return (x+thump)*np.minimum(1,t/.002)*np.clip((d+1.3-t)/.9,0,1)*v
def strings(m,d):
    f=hz(m); n=int((d+1.5)*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for det in(-.0022,0,.0025):
        ph=2*np.pi*f*(1+det)*t+.12*np.sin(2*np.pi*4.6*t+rng.random()*6)
        for k in range(1,6): x+=np.sin(k*ph+rng.random()*6)/k**2.1
    return x*np.clip(t/1.3,0,1)*np.clip((d+1.4-t)/1.4,0,1)
# D major, turning to the minor in the middle.  bass, chord tones
C={'D':(38,[57,62,66]),'A':(37,[57,61,64]),'Bm':(35,[59,62,66]),'G':(43,[59,62,67]),
   'Em':(40,[59,64,67]),'A7':(33,[57,61,67]),'F#':(42,[58,61,66]),'Gm':(43,[58,62,67])}
prog='D A Bm G D G Em A7 D A Bm G Em A7 D D Bm F# G D G Gm A7 D'.split()
# (bar, beat, midi, beats)
mel=[(0,0,66,2),(0,2,69,1),(0,3,74,1),(1,0,73,3),(1,3,69,1),(2,0,71,2),(2,2,74,1),(2,3,78,1),(3,0,76,1.5),(3,1.5,74,2.5),
(4,0,66,2),(4,2,69,1),(4,3,74,1),(5,0,79,2),(5,2,78,1),(5,3,74,1),(6,0,76,3),(6,3,71,1),(7,0,73,4),
(8,0,78,2),(8,2,76,1),(8,3,74,1),(9,0,76,3),(9,3,73,1),(10,0,74,2),(10,2,71,1),(10,3,66,1),(11,0,67,3),(11,3,69,1),
(12,0,71,1),(12,1,74,1),(12,2,79,2),(13,0,78,1),(13,1,76,2),(13,3,73,1),(14,0,74,4),
(20,0,74,2),(20,2,71,1),(20,3,67,1),(21,0,70,2),(21,2,74,2),(22,0,73,1),(22,1,69,1),(22,2,76,2),(23,0,74,4)]
ou=[(3,2.5,59,.5),(3,3,62,.5),(3,3.5,64,.5),(7,1.5,64,.5),(7,2,67,.5),(7,2.5,66,.5),(7,3,64,1),
(11,1.5,62,.5),(11,2,64,.5),(11,2.5,62,.5),(14,1.5,57,.5),(14,2,62,.5),(14,2.5,64,.5),(14,3,66,1),
(15,0,69,1.5),(15,1.5,67,.5),(15,2,66,.5),(15,2.5,64,.5),(15,3,66,1),
(16,0,71,1.5),(16,1.5,69,.25),(16,1.75,71,.25),(16,2,74,1),(16,3,71,1),(17,0,70,1.5),(17,1.5,73,.5),(17,2,70,1),(17,3,66,1),
(18,0,67,1),(18,1,71,.5),(18,1.5,69,.5),(18,2,67,1),(18,3,66,.5),(18,3.5,64,.5),(19,0,66,1.5),(19,1.5,64,.25),(19,1.75,66,.25),(19,2,62,2),(21,1.5,62,.5),(21,3,65,.5),(21,3.5,64,.5)]
T=lambda b,q:(b*4+q)*B+.15
for b,c in enumerate(prog):
    bass,ch=C[c]; last=b==BARS-1
    add(piano(bass,.62,3.6*B),T(b,0),-.25,.34)
    pat=[0,1,2,1,2,1,0,1]
    for i,p in enumerate(pat[:4] if last else pat):
        add(piano(ch[p],.34+.05*rng.random(),.9*B),T(b,i*.5)+rng.normal(0,.007),-.15+.12*p,.2)
    if b>=4:
        for m in ch: add(strings(m,4*B),T(b,0),(m%5-2)*.3,.011+.004*(b>=16))
for b,q,m,d in mel: add(piano(m,.7+.1*rng.random(),d*B),T(b,q)+rng.normal(0,.008),.12,.36)
for b,q,m,d in ou: add(oud(m,.85,d*B),T(b,q)+rng.normal(0,.008),.35,.25)
# hall
n=int(2.6*SR); t=np.arange(n)/SR; out=dry.copy()
for c in(0,1):
    ir=rng.normal(0,1,n)*np.exp(-t*2.6); F=np.fft.rfftfreq(n,1/SR)
    ir=np.fft.irfft(np.fft.rfft(ir)/(1+(F/2600)**2),n); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum())
    N=L+n; out[:,c]+=.33*np.fft.irfft(np.fft.rfft(dry[:,c],N)*np.fft.rfft(ir,N),N)[:L]
out*=np.clip((L-np.arange(L))/(3*SR),0,1)[:,None]; out=np.tanh(out/np.abs(out).max()*1.1)*.8
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
