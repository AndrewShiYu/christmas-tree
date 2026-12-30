# Original ambient score "Winter Starlight", rendered without samples or external music.
from array import array
from math import sin, pi, exp, sqrt, tanh
from pathlib import Path
import wave, random, os, sys
SR=24000
beat=60/76; bar=3*beat; bars=16; total=round(bars*bar*SR)
L=array('f',[0])*total; R=array('f',[0])*total
rng=random.Random(834619)
tau=2*pi
def add(note,start,dur,amp,pan,voice):
    f=440*2**((note-69)/12)
    count=round(dur*SR); off=round(start*SR); l=sqrt((1-pan)/2);r=sqrt((1+pan)/2)
    for j in range(count):
        x=j/SR; phase=tau*f*x
        if voice=='celesta':
            env=min(1,x/.012)*exp(-3.6*x)*min(1,(dur-x)/.14)
            value=(sin(phase)+.23*sin(2.01*phase)*exp(-5*x)+.11*sin(3.98*phase)*exp(-7*x)+.045*sin(6.04*phase)*exp(-11*x))*env
        elif voice=='piano':
            env=min(1,x/.022)*exp(-1.9*x)*min(1,(dur-x)/.15)
            value=(sin(phase)+.26*sin(2*phase)*exp(-3*x)+.10*sin(3*phase)*exp(-4*x)+.065*sin(4.01*phase)*exp(-6*x))*env
        else:
            env=min(1,x/.36)*min(1,(dur-x)/.5)
            value=(sin(phase+0.15*sin(tau*.31*x))+.26*sin(1.002*phase)+.13*sin(2*phase))*env
        k=(off+j)%total; y=value*amp
        L[k]+=y*l;R[k]+=y*r
def bell(start,amp,pan):
    # Synthesized sleigh-like shimmer, no sample.
    length=round(.15*SR); off=round(start*SR)
    for j in range(length):
        t=j/SR; e=min(1,t/.004)*exp(-32*t)
        y=(.55*sin(tau*3671*t)+.28*sin(tau*4217*t)+.17*(rng.random()*2-1))*amp*e
        k=(off+j)%total; L[k]+=y*sqrt((1-pan)/2);R[k]+=y*sqrt((1+pan)/2)
# Emaj7, C#m9, Amaj7, Bsus, G#m7, Amaj7, F#m9, Badd6, etc.
chords=[(40,[52,56,59,63]),(37,[49,52,56,59,63]),(45,[52,57,61,64]),(47,[54,59,64,66]),
        (44,[51,56,59,66]),(45,[52,57,61,64]),(42,[49,54,57,64]),(47,[51,54,59,68]),
        (40,[52,56,59,66]),(39,[51,54,59,63]),(37,[49,52,56,66]),(45,[52,57,59,64]),
        (42,[49,54,57,61]),(44,[51,56,59,66]),(47,[54,59,61,64]),(40,[52,56,59,63])]
# A newly composed asymmetrical melody, not a rendition of a Christmas song.
melody=[[(.25,76),(.94,71),(1.45,73),(2.22,78)],[(0,80),(.73,75),(1.67,76)],[(.42,73),(1.22,69),(1.78,71),(2.57,76)],[(.17,78),(1.12,73),(2.17,71)],
        [(.3,75),(.91,80),(1.56,78),(2.4,75)],[(0,76),(.62,73),(1.62,69)],[(.34,71),(1.05,69),(1.7,73),(2.5,81)],[(.1,80),(.96,78),(2.13,75)],
        [(.25,83),(.81,78),(1.52,80),(2.29,76)],[(.4,75),(1.33,78),(2.1,71)],[(.08,73),(.78,76),(1.63,80),(2.4,83)],[(.05,81),(1.2,76),(2.22,73)],
        [(.45,78),(1.08,76),(1.71,73),(2.55,69)],[(.28,71),(1.04,75),(2.04,78)],[(0,80),(.74,76),(1.52,73),(2.24,75)],[(.22,76),(1.27,71),(2.1,68)]]
for i,(bass,notes) in enumerate(chords):
    start=i*bar
    add(bass,start,.8*bar,.115,-.12,'pad')
    for n in notes: add(n,start-.12,bar+.24,.014,(n%5-2)*.12,'pad')
    for j in range(6):
        note=notes[(j + (i%2))%len(notes)]
        if j in (1,4):note+=12
        add(note,start+j*beat/2,.87,.085 if j==0 else .047,(-1 if j%2 else 1)*.28,'piano')
    for pos,n in melody[i]:
        add(n,start+pos*beat,1.55,.102, .18 if i%2 else -.18,'celesta')
    for j in (1,3,5): bell(start+j*beat/2,.021 if j==3 else .012,(-1 if j==3 else 1)*.4)
# Wraparound short reverb/delay to make the looping seam natural.
dryL=L[:]; dryR=R[:]
for d,g in ((.087,.13),(.151,.08),(.237,.052)):
    shift=round(d*SR)
    for j in range(total):
        k=(j-shift)%total
        L[j]+=dryR[k]*g;R[j]+=dryL[k]*g
peak=max(max(abs(a) for a in L),max(abs(a) for a in R));gain=.66/max(peak,1e-7)
pcm=array('h')
for l,r in zip(L,R):
    pcm.extend((round(32767*tanh(l*gain)),round(32767*tanh(r*gain))))
if sys.byteorder!='little':pcm.byteswap()
p=Path(sys.argv[1]);p.parent.mkdir(parents=True,exist_ok=True)
with wave.open(str(p),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes())
print(f"{p.name}: {total/SR:.2f}s, stereo {SR}Hz, {p.stat().st_size} bytes, peak {peak:.3f}")
