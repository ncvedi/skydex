"""Starting barycentric state of an object from its MPC orbit (get-orb JSON in ./work/mpc/). From findings/code/2025-nz546/loadobs.py."""
import json, os, sys
import numpy as np, rebound
from tnolib import core

def mpc_state(desig, jd_tdb0):
    """Barycentric ICRF state at jd_tdb0 from the MPC heliocentric ecliptic KEP elements (2-body to jd0)."""
    orb = json.load(open(f"./work/mpc/{desig.replace(' ','_')}_orb.json"))[0]["mpc_orb"][0]
    a, e, i, node, peri, M = orb["KEP"]["coefficient_values"]
    ep = orb["epoch_data"]["epoch"] + 2400000.5
    sim = rebound.Simulation(); sim.G = 1.0
    sim.add(m=core.GM_SUN)
    sim.add(primary=sim.particles[0], m=0, a=a, e=e, inc=np.radians(i), Omega=np.radians(node), omega=np.radians(peri), M=np.radians(M))
    p = sim.particles[1]
    eps = np.radians(84381.448 / 3600)
    Rx = np.array([[1, 0, 0], [0, np.cos(eps), -np.sin(eps)], [0, np.sin(eps), np.cos(eps)]])
    r = Rx @ np.array([p.x, p.y, p.z]); v = Rx @ np.array([p.vx, p.vy, p.vz])
    sp, sv = core.sun_bary(ep)
    rb = r + sp[0]; vb = v + sv[0]
    r1, v1 = core.kepler_prop(rb[None], vb[None], np.array([jd_tdb0 - ep]))
    return np.concatenate([np.asarray(r1).reshape(3), np.asarray(v1).reshape(3)])
