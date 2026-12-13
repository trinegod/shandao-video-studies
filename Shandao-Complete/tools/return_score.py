"""Generate the stereo score from oscillators and filtered noise at 48 kHz. No samples."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'film/summit.wav'
sr=48000
N=sr*26
z=np.arange(N)/sr
rng=np.random.default_rng(625071)
tape=np.zeros((N,2))
def rms(y):return np.sqrt(np.mean(y*y))
def band(noise,lo,hi,order=3):
 result=signal.sosfilt(signal.butter(order,[lo,hi],btype='bandpass',fs=sr,output='sos'),noise)
 return result/(rms(result)+1e-10)
def noise(lo,hi,n=N):return band(rng.normal(size=n),lo,hi)
def lay(x,at=0,pan=0):
 a=int(at*sr);b=min(N,a+len(x));q=b-a
 if q<=0:return
 angle=(np.clip(pan,-1,1)+1)*np.pi*.25
 if np.ndim(angle)>0:angle=angle[:q]
 tape[a:b,0]+=x[:q]*np.cos(angle);tape[a:b,1]+=x[:q]*np.sin(angle)
def bell(at,f,vol,pan,life=1,bronze=False):
 t=z[:min(int(sr*life*6.5),N)]
 weight=(1-np.exp(-t/.0043))
 y=t*0
 for i,(mult,amp,dec) in enumerate([(1,.76,1.64),(1.004,.4,1.45),(1.502,.22,1.18),(2.013,.21,.89),(2.65,.17,.6),(3.005,.088,.59),(4.737,.103,.23),(5.92,.097,.125),(7.98,.033,.15)] if bronze else [(1,.9,.8),(2.011,.21,.51),(3.98,.12,.37),(5.18,.064,.21),(6.215,.03,.12)]):
  y+=amp*np.sin(np.pi*2*(mult*f*t+.067*(1-np.exp(-t*21))+.006*np.sin(t*19)))*np.exp(-t/(life*dec))
 y+=.096*noise(920,5800,len(t))*np.exp(-t/.016)
 lay(y*weight*vol,at,pan)
# Starts one second before the leaf and continues one second into the opening.
def arc(c,w):return np.exp(-((z-c)/w)**2)
def section(a,b,w=.24):return .5*(np.tanh((z-a)/w)-np.tanh((z-b)/w))
def tone(hz,env,level,pan):
 lay(level*env*np.sin(2*np.pi*hz*z+.11*np.sin(z*3.1+pan)),0,pan)
# From a single note in the vial to the low note carried by the rails
for side in [-1,1]:
 for i,(f,a) in enumerate([(55,.051),(82.41,.032),(110,.034),(164.81,.024),(246.94,.013),(329.63,.013)]):
  tone(f+side*(.044+i*.031),(.68+.23*np.sin(1.2*z+i))*(1-.71*arc(10.76,1.4)),a,side*.66)
 for c,f,w in [(2.4,493.88,2.43),(4.7,587.33,1.51),(6.6,246.94,2.2),(8.7,220,2.0),(10.62,185,1.43),(13.4,146.83,2.07),(17.6,196,2.37),(21.05,220,1.96),(23.57,246.94,1.53)]:
  tone(f+side*.17,arc(c,w),.019,side*.59)
 lay(noise(3440,9800)*.0073*(.15+section(7.1,26,.83)),0,.84*side)
 lay(noise(133,807)*(.026*arc(7.94,1.38)+.021*arc(10.1,1.1)+.014*arc(18.6,2.65)+.0093*section(17,26,.85)),0,.82*side)
bell(.948,987.77,.068,-.49,.78);bell(1.43,493.88,.078,.29,1.26,True)
for j in range(4):
 bell(2.05+j*.51,[987.77,1318.51,1479.98,1760][j],.025,.54*np.sin(2*j),.66)
# Crescendo through the leaf, compressed silence before the cut to the tower
w=np.pi*2/sr*np.cumsum(55+16*np.exp(-((z-5.5)/1.48)**2))
lay(arc(5.01,.55)*(.055*np.sin(w)+.018*noise(320,1550)),0,.05)
bell(5.536,109.99,.182,-.07,2.08,True);bell(5.57,659.25,.058,.32,1.06)
bell(7.78,493.88,.049,-.23,1.23,True);bell(9.92,329.63,.041,.33,1.8)
bell(11.694,739.99,.054,-.66,.63)
# Train, widening from a thin electric whine into two low wheelsets per car.
env=section(12.54,17.89,.61)*(.54+.48*section(14.56,17.6,.19))
phase=np.pi*2/sr*np.cumsum(122-14*np.tanh((z-15.16)*1.62))
lay((noise(34,203)*.077+noise(254,1620)*.028+noise(2170,6450)*.012+.054*np.sin(phase)+.019*np.sin(phase*6.02))*env,0,.64*np.tanh((z-14.29)*1.1))
for i in range(6):
 for t0 in [0,.102,.52,.621]:
  t=z[:int(.38*sr)]
  hit=(.11*noise(52,222,len(t))+.035*noise(608,2834,len(t))+.06*np.sin(2*np.pi*t*(181-126*t)))*np.exp(-t*24)*(1-np.exp(-t*680))
  lay(hit,13.04+i*.789+t0,.18*np.sin(i))
def drum(at,f,vol):
 t=z[:int(sr*1.31)]
 env=(1-np.exp(-t*490))*np.exp(-t*4.26)
 sig=np.sin(2*np.pi*(t*f+1.9*(1-np.exp(-t*27))))+.34*np.sin(2*np.pi*t*f*1.517)+noise(160,1490,len(t))*.4*np.exp(-t*31)
 lay(env*vol*sig,at,0)
for at,f,v in [(5.553,52,.23),(10.7,66,.11),(11.702,55,.183),(13.59,55,.18),(14.175,63,.13),(14.597,41.2,.334),(15.32,55,.178),(16.78,55,.159),(17.88,49,.295),(21.96,55,.079)]:drum(at,f,v)
bell(14.581,110,.16,.09,1.71,True)
bell(17.91,164.81,.169,-.21,2.0,True);bell(18.09,659.25,.061,.18,1.24)
for at,pan in [(15.67,.58),(16.12,-.54),(16.61,.2),(18.05,-.2),(21.63,.56),(22.37,-.78),(22.96,.49)]:
 lay((.036*noise(81,385)+.011*noise(1061,3510))*arc(at,.179),0,pan)
for i in range(3):
 bell(20.50+i*.42,[493.88,659.25,880][i],.047,-.5+i*.47,.96)
for i in range(107):
 t=z[:int(.079*sr)];pan=rng.uniform(-.83,.83)
 lay(.0095*noise(2651,8890,len(t))*np.exp(-t*81),rng.uniform(21.47,22.96),pan)
bell(23.57,329.63,.053,.47,1.23)
bell(24.57,493.88,.046,-.59,1.19,True)
dry=tape.copy()
for ch in [0,1]:
 t=z[:sr*3];ir=noise(105,4240,len(t))*np.exp(-t/.62)*(1-np.exp(-t*28));ir/=np.linalg.norm(ir)
 tape[:,ch]+=.322*signal.fftconvolve(dry[:,ch]*.81+dry[:,1-ch]*.19,ir)[:N]
tape*=np.clip(np.minimum(z/.9,(26-z)/1.14),0,1)[:,None]**1.24
tape=.87*np.tanh(tape*2.42)
print('RMS',rms(tape),'peak',np.abs(tape).max())
wavfile.write(out,sr,np.int16(tape*32767))
