"""Generate the stereo score from oscillators and filtered noise at 48 kHz. No samples."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'film/bridge.wav'
sr=48000
N=sr*49
z=np.arange(N)/sr
rng=np.random.default_rng(39101)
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
# Time 0 is one second before Study 02. A long crossing between separate pictures.
def arc(c,w):return np.exp(-((z-c)/w)**2)
def section(a,b,w=.24):return .5*(np.tanh((z-a)/w)-np.tanh((z-b)/w))
def tone(hz,env,level,pan):
 lay(level*env*np.sin(2*np.pi*hz*z+.11*np.sin(z*3.1+pan)),0,pan)
def breath(c,w,amp,pan):
 lay((noise(440,2300)*.55+noise(114,370)*.8+noise(4710,8300)*.22)*arc(c,w)*amp,0,pan)
# Modal ground. The note in the gate becomes a rail hum, then a resonance in the glass.
for side in [-1,1]:
 for i,(hz,amp) in enumerate([(55,.052),(82.407,.03),(110,.042),(164.81,.026),(220,.012),(293.665,.009),(329.628,.009)]):
  f=hz+(.058+i*.026)*side
  env=.77+.15*np.sin(z*(.33+i*.061)+i+side*1.3)+.12*np.cos(z*1.22)
  tone(f,env*(1-.39*arc(14,3.2)-.42*arc(32.06,.49)),amp,.52*side)
 for j,(hz,a,b) in enumerate([(493.88,0,4.9),(329.63,3.9,10.65),(246.94,9.1,15),(146.83,14.98,23.2),(196,21.6,28.5),(246.94,25,32),(164.81,31,37),(185.0,37,42),(220,40.3,46.5),(246.94,44,49.4)]):
  tone(hz+side*.21,section(a,b,1.25),.012 if j<2 else .022,.64*side)
 # The rain returns two seconds before the shrine.
 wet=.24+.79*section(23.1,29,.36)+.35*section(29,42.75)
 lay(wet*(.008*noise(225,770)+.012*noise(3240,10300)),0,side*.89)
 for j in range(171):
  t=z[:int(.097*sr)];at=rng.uniform(23.1,42.6);fq=rng.uniform(380,2910)
  lay((.016 if at<29 else .005)*np.sin(np.pi*2*t*fq*(1+t*1.2))*np.exp(-97*t)*(1-np.exp(-690*t)),at,side*rng.random())
# Bell tail in the lattice, dry seeds brushing together.
bell(.344,493.88,.076,-.245,1.22,True);bell(.719,987.77,.038,-.57,.87)
bell(1.19,164.81,.118,.13,1.77,True)
for i,t0 in enumerate([1.82,2.7,3.82,5.4]):
 for j in range(40):
  t=z[:int(.05*sr)]
  lay(.0093*noise(1470,8900,len(t))*np.exp(-t*113),t0+abs(rng.normal(0,.188)),i*.36-.64)
bell(4.13,659.25,.063,-.42,1.11)
breath(6.16,.212,.029,.21);bell(6.225,110,.156,.17,1.4,True)
for i,(t,f) in enumerate([(7.31,987.77),(7.82,1318.51),(9.0,659.25),(11.53,880)]):bell(t,f,.076-i*.007,i*.28-.44,.88)
# Trestle. Low pitched mechanical oscillation and two-part wheel contacts.
proximity=section(12.52,24.63,.83)
phase=np.pi*2*np.cumsum(111+8*np.tanh((z-11.74)*2)-13*np.tanh((z-21.2)*.51))/sr
lay((.044*noise(44,185)+.015*noise(470,1300)+.057*np.sin(phase)+.013*np.sin(phase*7.035))*proximity,0,.36*np.sin(z*.88))
for i in range(16):
 for a in [0,.092]:
  t=z[:int(.35*sr)]
  lay((noise(74,280,len(t))*.097+noise(1040,3750,len(t))*.017+.053*np.sin(t*2016))*np.exp(-t*24)*(1-np.exp(-t*590)),12.84+i*.69+.0038*i*i+a,.24*np.sin(i))
for p in (27,66,105,143,180,218,256):breath(13+(p-1)/24,.12,.022,-.61*np.tanh((z-(13+p/24))*9))
bell(13.01,146.83,.132,0,1.46,True);bell(17.41,587.33,.051,-.36,1.18);bell(18.72,659.25,.059,.33,1.1)
bell(19.67,164.81,.164,-.32,1.6,True);bell(22.98,739.99,.043,.17,.94)
# Stone threshold, cedar counter and the cat closing its eyes.
bell(24.64,110,.166,-.22,2.17,True);bell(25.22,329.63,.062,.48,1.35)
bell(27.13,493.88,.06,.08,1.61);breath(28.8,.16,.023,.021)
for i in [0,.27]:
 t=z[:int(.35*sr)]
 lay((.089*np.sin(2*np.pi*193*t)+noise(91,381,len(t))*.076+noise(900,8000,len(t))*.021)*np.exp(-t*28),28.87+i,0)
for k in range(8):tone((28.5+.51*np.sin(k))*(1+k),arc(32.8,2.1)*(.55+.45*np.sin(6.05*z)),.023/(1+.11*k),-.08)
bell(30.8,587.33,.043,-.38,1.21);bell(34.84,987.77,.046,-.16,1.41)
bell(35.24,739.99,.033,.47,.71)
# An updraft, the vial and one last faint echo of the tram
bell(36.94,146.83,.145,.02,1.94,True);breath(38.74,.69,.021,.49*np.tanh((z-38.6)*1.5))
bell(40.46,493.88,.071,-.3,1.33);bell(42.21,987.77,.05,-.21,.86);bell(42.68,164.81,.125,0,1.33,True)
bell(43.26,659.25,.047,.26,1.23);bell(44.912,880,.06,.45,.78)
lay((.016*noise(60,155)+.007*noise(640,2777)+.019*np.sin(phase))*arc(46.83,.828),0,.65*np.tanh((z-46.8)*2))
bell(46.91,329.63,.052,-.24,1.06);bell(48.24,493.88,.065,.044,.82,True)
# Related enclosure to Rainbell III
# Glossy narrow lane reflections into a longer stone hall
dry=tape.copy()
for ch in [0,1]:
 t=z[:sr*3];ir=noise(160,4300,len(t))*np.exp(-t/.586)*(1-np.exp(-t*22));ir=ir/np.linalg.norm(ir)
 wet=signal.fftconvolve(dry[:,ch]*.71+dry[:,1-ch]*.29,ir)[:N]
 tape[:,ch]+=.36*wet
 for delay,level in [(.092,.15),(.157,.10),(.274,.074)]:
  d=int((delay+ch*.013)*sr)
  tape[d:,ch]+=level*dry[:-d,1-ch]
tape*=np.clip(np.minimum(z/.64,(49-z)/.484),0,1)[:,None]**1.12
tape=np.tanh(tape*2.34)*.91
wavfile.write(out,sr,(tape*32767).astype(np.int16))
print('Peak',np.abs(tape).max(),'rms',rms(tape))
