"""Short-term 1:1 classification of 2025 NY189 clones, with a Neptune-massless control.
Usage: coclass.py fitjson fitname nclones tmax_yr out.json [massless_neptune 0/1]
WHFast (0.5 yr), Sun + inner planets combined, Jupiter-Neptune from DE440s; phi = lambda - lambda_Neptune sampled every 20 yr.
Class per clone over the run: circulating (phi visits all 36 10-deg bins); L5 tadpole (phi stays within 180-360 and never within
10 deg of 0); L4 tadpole (stays within 0-180, never within 10 deg of 0); quasi-satellite (stays within +-90 deg of 0);
horseshoe (spans both sides of 180 but never within 10 deg of 0); mixed otherwise.
Run from the repository root, e.g. PYTHONPATH=findings/code/2025-ny189:findings/code/2025-nz546:findings/code/2025-nm236 RTP_DATA=./data \
  python3 findings/code/2025-ny189/coclass.py work/fit_ny189.json all 100 1e6 work/coclass_all_1Myr.json"""
import sys, json, os, numpy as np, rebound
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("RTP_DATA", "./data")
from tnolib import core
from tnolib.nbody import GM
fitjson, fitname, ncl, tmax, out = sys.argv[1:6]; ncl = int(ncl); tmax = float(tmax)
massless = len(sys.argv) > 6 and sys.argv[6] == '1'
F = json.load(open(fitjson))[fitname]; x = np.array(F['state']); cov = np.array(F['cov']); jd0 = F['jd0']
rng = np.random.default_rng(21); C = np.vstack([x, rng.multivariate_normal(x, cov, ncl)])
eps = np.radians(84381.448 / 3600); Rx = np.array([[1, 0, 0], [0, np.cos(eps), np.sin(eps)], [0, -np.sin(eps), np.cos(eps)]])
YR = 365.25; k = core.kernel(); sim = rebound.Simulation(); sim.G = 1.0
inner = [10, 1, 2, 3, 4]; m_in = sum(GM[b] for b in inner)
pin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[0] for b in inner) / m_in / core.AU_KM
vin = sum(GM[b] * k[0, b].compute_and_differentiate(jd0)[1] for b in inner) / m_in / core.AU_KM
def add(m, p, v):
    p = Rx @ p; v = Rx @ v * YR; sim.add(m=m * YR ** 2, x=p[0], y=p[1], z=p[2], vx=v[0], vy=v[1], vz=v[2])
add(m_in, pin, vin)
for b in (5, 6, 7, 8):
    p, v = k[0, b].compute_and_differentiate(jd0)  # control: Neptune kept as a massless marker on its own orbit
    add(0.0 if (massless and b == 8) else GM[b], p / core.AU_KM, v / core.AU_KM)
for c in C: add(0.0, c[:3], c[3:])
sim.N_active = 5; sim.testparticle_type = 0; sim.integrator = "whfast"; sim.dt = 0.5
sim.ri_whfast.safe_mode = 0; sim.ri_whfast.corrector = 11; sim.move_to_com()
ns = int(tmax / 20); PHI = np.zeros((ns, len(C)), np.float32); A = np.zeros((ns, len(C)), np.float32)
for s in range(ns):
    sim.integrate((s + 1) * 20.0, exact_finish_time=0)
    sun = sim.particles[0]; lam = []; aa = []
    for i in range(4, sim.N):
        orb = sim.particles[i].orbit(primary=sun); lam.append(np.degrees(orb.l) % 360); aa.append(orb.a)
    lam = np.array(lam); PHI[s] = (lam[1:] - lam[0]) % 360; A[s] = aa[1:]
def classify(p):
    b = np.zeros(36, bool); b[(p // 10).astype(int) % 36] = True
    if b.all(): return 'circulating'
    if p.min() > 180 and p.max() < 360 and not ((p < 10) | (p > 350)).any(): return 'L5 tadpole'
    if p.max() < 180 and p.min() > 0 and not ((p < 10) | (p > 350)).any(): return 'L4 tadpole'
    q = (p + 180) % 360 - 180
    if np.abs(q).max() < 90: return 'quasi-satellite'
    if not ((p < 10) | (p > 350)).any(): return 'horseshoe'
    return 'mixed'
cls = [classify(PHI[:, j]) for j in range(len(C))]
half = [(float(PHI[:, j].max() - PHI[:, j].min()) / 2) for j in range(len(C))]
res = dict(fit=fitname, n=len(C), tmax_yr=tmax, neptune_massless=massless, classes={c: cls.count(c) for c in set(cls)}, nominal=cls[0],
           phi_center_nominal=float(np.degrees(np.angle(np.mean(np.exp(1j * np.radians(PHI[:, 0]))))) % 360), half_amp_nominal=half[0],
           half_amp_median=float(np.median(half)), half_amp_p16_p84=[float(np.percentile(half, 16)), float(np.percentile(half, 84))],
           libration_period_yr=None)
# libration period of the nominal from zero crossings of phi - mean
# libration of the nominal: smooth phi over 500 yr (25 samples) to remove short-period terms, then FFT peak and smoothed half-amplitude
if cls[0] != 'circulating':
    sm = np.convolve(PHI[:, 0], np.ones(25) / 25, mode='valid'); q = sm - sm.mean()
    f = np.fft.rfftfreq(len(q), 20.0); P = np.abs(np.fft.rfft(q)); P[0] = 0
    res['libration_period_yr'] = float(1 / f[np.argmax(P)]); res['half_amp_nominal_smoothed'] = float((sm.max() - sm.min()) / 2)
    hs = [float((lambda z: (z.max() - z.min()) / 2)(np.convolve(PHI[:, j], np.ones(25) / 25, mode='valid'))) for j in range(len(C))]
    res['half_amp_smoothed_median'] = float(np.median(hs)); res['half_amp_smoothed_p16_p84'] = [float(np.percentile(hs, 16)), float(np.percentile(hs, 84))]
print(json.dumps(res, indent=1)); json.dump(res, open(out, 'w'), indent=1)
np.savez(out.replace('.json', '.npz'), phi=PHI[::5, :21], a=A[::5, :21])
