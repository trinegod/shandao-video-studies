"""Generate the stereo score from oscillators and filtered noise at 48 kHz. No samples."""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'mix.wav'
sr=48000
N=sr*12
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
# Warm cobalt drone, slow rhythmic beating
for k,f in enumerate((55,82.407,110,164.81,220,293.665,329.628)):
 a=[.060,.038,.042,.021,.012,.007,.005][k]
 for dir in (-1,1):
  env=.76+.22*np.sin(.87*z+k*1.42+dir*.47)
  lay(a*env*np.sin(2*np.pi*(f*z+(.03+k*.021)*z*dir+.052*np.sin(z*(.77+k*.174)))),0,.54*dir)
for side in [-1,1]:
 # wet rooftops, rain at several distances
 lay(noise(195,710)*.01*(1+.23*np.sin(2.7*z)),0,side*.68)
 lay(noise(3700,11400)*.006*(.92+.16*np.cos(1.75*z)),0,side*.91)
 for j in range(112):
  at=rng.uniform(.07,11.96);f=rng.uniform(620,3730);t=z[:int(.09*sr)]
  lay(.013*(.25+rng.random())*np.sin(2*np.pi*f*t*(1+1.3*t))*np.exp(-t*117)*(1-np.exp(-t*640)),at,side*rng.random())
# Electric train from left to right with a brief Doppler fall
proximity=1/(1+((z-1.75)/1.14)**4)
sweep=np.tanh((z-1.78)*2.2);phase=2*np.pi*np.cumsum(113-7*sweep)/sr
wheels=noise(41,205)*.067+noise(380,1450)*.019+noise(1420,4930)*.012
lay((wheels+.036*np.sin(phase)+.012*np.sin(phase*7.035))*proximity,0,sweep*.7)
for j in range(5):
 for pair in (0,.097):
  a=.63+j*.472+pair;t=z[:int(.4*sr)]
  clack=(noise(100,327,len(t))*.15+noise(1650,4770,len(t))*.033+.071*np.sin(t*2013))*np.exp(-t*26)*(1-np.exp(-t*500))
  lay(clack,a,.06)
# Air rush under truss, quiet electric sign above the right shop
swoosh=np.exp(-((z-4.31)/.43)**2)
lay(swoosh*(.06*noise(50,207)+.022*noise(360,1390)),0,.16)
lay(.013*np.sin(2*np.pi*240*z+.12*np.sin(z*113))*(.6+.26*np.sin(z*41))*np.exp(-((z-6.25)/1.04)**2),0,.85)
bell(.085,164.81,.083,-.14,1.53,True)
bell(3.46,659.25,.071,-.52,.79)
bell(3.86,880,.047,-.23,.7)
bell(4.77,110,.224,.016,2.4,True)
bell(5.39,440,.066,-.32,1.31)
bell(6.82,587.33,.075,-.31,1.27)
bell(7.21,659.25,.052,-.21,1.03)
bell(8.32,329.63,.076,.48,1.5)
bell(9.16,146.83,.208,0,1.7,True)
bell(10.14,880,.041,-.31,.88)
# Tiny lateral stereo details as the camera moves underneath each drying line
for t0,pan,f0 in [(6.14,-.46,1328.4),(7.82,-.29,1172.6),(9.12,.58,982.4)]:
 lay((noise(1080,2430)*.0033+noise(4280,9720)*.0052)*np.exp(-((z-t0)/.26)**2)*(.65+.26*np.sin(z*43)+.21*np.sin(z*89)),0,pan)
 bell(t0-.48,f0,.022,pan,.4)
 bell(t0-.398,1.004*f0,.013,pan,.43)
 for j in range(29):
  t=z[:int(.06*sr)]
  lay(.006*noise(1770,8800,len(t))*np.exp(-t*99)*(1-np.exp(-t*1443)),t0+rng.normal(0,.128),pan+.28*np.cos(j))
# An airy harmonic recedes as the sun fills the frame
breath=np.sin(2*np.pi*(493.88*z+.038*np.sin(24*z)))+.35*np.sin(2*np.pi*740.0*z)
lay(.012*(breath+noise(441,591)*.26)*np.exp(-((z-10.98)/1.11)**2),0,-.14)
# The willow on the left, its higher partial answered by the far gate
bell(.155,493.88,.083,-.62,.71,True)
bell(.515,987.77,.023,-.68,.54)
bell(10.64,493.88,.031,.21,1.39,True)
lay(noise(1260,6350)*.0091*np.exp(-((z-.48)/.36)**2),0,-.81)
# A few wider drops hit slate and collect at the mouth of the street
for side in (-1,1):
 for _ in range(43):
  t=z[:int(.144*sr)];at=rng.uniform(3.91,9.57)
  phase=np.cumsum(2*np.pi/sr*(rng.uniform(450,1410)+2300*(1-np.exp(-t*28))))
  env=np.exp(-t*rng.uniform(50,99))*(1-np.exp(-t*2200))
  lay(env*(.016*np.sin(phase)+noise(600,5300,len(t))*.0083),at,side*rng.uniform(.23,.97))
# Glossy narrow lane reflections into a longer stone hall
dry=tape.copy()
for ch in [0,1]:
 t=z[:sr*3];ir=noise(160,4300,len(t))*np.exp(-t/.586)*(1-np.exp(-t*22));ir=ir/np.linalg.norm(ir)
 wet=signal.fftconvolve(dry[:,ch]*.71+dry[:,1-ch]*.29,ir)[:N]
 tape[:,ch]+=.36*wet
 for delay,level in [(.092,.15),(.157,.10),(.274,.074)]:
  d=int((delay+ch*.013)*sr)
  tape[d:,ch]+=level*dry[:-d,1-ch]
tape*=np.clip(np.minimum(z/.10,(12-z)/.87),0,1)[:,None]**1.12
tape=np.tanh(tape*2.22)*.91
wavfile.write(out,sr,(tape*32767).astype(np.int16))
print('Peak',np.abs(tape).max(),'rms',rms(tape))
