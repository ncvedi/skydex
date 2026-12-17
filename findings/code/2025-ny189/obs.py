"""Observation loaders for 2025 NY189.
MPC: ./work/mpc/2025_NY189_obs.json (MPC get-obs, ADES_DF). Rubin 2026 alerts: ./work/fink/ny189_alerts.json (Fink/LSST 'sources').
DECam 2019: ./work/decam_nsc.json (decam_refind.py, NSC DR2). DECam 2023: Cerati (2026) archival_positions.csv (arXiv:2611.38833 ancillary)."""
import json, csv, os, numpy as np
from astropy.time import Time
def mpc_rows(desig='2025 NY189'):
    js = json.load(open(f"./work/mpc/{desig.replace(' ', '_')}_obs.json"))[0]["ADES_DF"]
    out = []
    for r in js:
        sra = float(r["rmsra"]) if r.get("rmsra") not in (None, "") else 0.2
        sde = float(r["rmsdec"]) if r.get("rmsdec") not in (None, "") else 0.2
        out.append(dict(t=r["obstime"], ra=float(r["ra"]), dec=float(r["dec"]), sra=max(sra, 0.05), sdec=max(sde, 0.05),
                        stn=r["stn"], src="Rubin 2025 (MPC)", band=r.get("band"), mag=r.get("mag")))
    return out
def alert_rows(path='./work/fink/ny189_alerts.json'):
    out = []
    for a in json.load(open(path)):
        t = Time(a['r:midpointMjdTai'], format='mjd', scale='tai').utc.isot
        out.append(dict(t=t, ra=a['r:ra'], dec=a['r:dec'], sra=max(np.hypot(a['r:raErr'] * 3600, .05), .1), sdec=max(np.hypot(a['r:decErr'] * 3600, .05), .1),
                        stn='X05', src='Rubin alert 2026', band=a['r:band'], mag=round(31.4 - 2.5 * np.log10(a['r:psfFlux']), 2), id=str(a['r:diaSourceId'])))
    return out
def decam2019(path='./work/decam_nsc.json'):
    out = json.load(open(path))
    for d in out: d.update(sra=float(np.hypot(d['rmsra'], .05)), sdec=float(np.hypot(d['rmsdec'], .05)), stn='W84', src='DECam 2019 (NSC DR2)')
    return out
def cerati(path, years=None):
    out = []
    for r in csv.DictReader(l for l in open(path) if not l.startswith('#')):
        if r['designation'] != '2025 NY189': continue
        if years and r['obsTime'][:4] not in years: continue
        s = float(np.hypot(float(r['sigma_arcsec']), .05))
        out.append(dict(t=r['obsTime'], ra=float(r['ra']), dec=float(r['dec']), sra=s, sdec=s, stn='W84', src=f"DECam {r['obsTime'][:4]} (Cerati 2026)", band=r['filter'], mag=float(r['mag_G']), exp=r['exposure']))
    return out
