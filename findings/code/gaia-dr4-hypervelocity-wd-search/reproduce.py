#!/usr/bin/env python3
"""Reproduce the Gaia DR4 rerun of the El-Badry et al. (2026, arXiv:2606.11293) hypervelocity white dwarf search.

  python3 reproduce.py            # re-fetch every candidate in catalog.csv from Gaia DR4 and Pan-STARRS DR2,
                                  # recompute v_perp, P(v_perp > 600 / 1000 km/s), the M_G limit and the PS1 motion check
  python3 reproduce.py --spectra  # also look up archival spectra (SDSS, DESI DR1, LAMOST DR11, SDSS white dwarf
                                  # catalogues) for every candidate and ruled-out row, via the CfA VizieR mirror
  python3 reproduce.py --search   # also rerun the full-sky DR4 query (about 30-40 min; the anonymous ESA archive
                                  # aborts jobs after 60 s, so the sky is split by source_id into HEALPix chunks)

Needs requests, pandas, numpy. Public archives only (ESA Gaia TAP, MAST PS1 DR2 API, VizieR)."""
import io, sys, time, os
import numpy as np, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor

ESA = "https://gea.esac.esa.int/tap-server/tap"
PS1 = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2"
HERE = os.path.dirname(os.path.abspath(__file__))
S = requests.Session(); S.headers["User-Agent"] = "skydex-reproduce/0.1"

# El-Badry et al. 2026 Sec. 2.4 cuts, written division-free (identical for parallax > 0; DR4 has rows with
# parallax + parallax_error = 0 that make the original form fail with "division by zero"; parallax == 0 kept).
CUTS = """phot_g_mean_mag < {glim} and bp_rp < 0.5 and pm > 50 and ruwe < 1.4
and ( (parallax > 0 and 4.74*pm > 600*parallax and 4.74*pm > 400*(parallax + parallax_error)) or parallax <= 0 )"""

def tap(q, sync=True, wait=600):
    d = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}
    if sync:
        r = S.post(ESA + "/sync", data=d, timeout=150); r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
    d["PHASE"] = "RUN"; r = S.post(ESA + "/async", data=d, timeout=150, allow_redirects=False)
    job = r.headers["Location"]; t0 = time.time()
    while True:
        ph = S.get(job + "/phase", timeout=60).text.strip()
        if ph == "COMPLETED": return pd.read_csv(io.StringIO(S.get(job + "/results/result", timeout=300).text))
        if ph in ("ERROR", "ABORTED") or time.time() - t0 > wait: raise RuntimeError(ph)
        time.sleep(3)

def search(glim=21.0):
    """Full-sky query in level-2 HEALPix source_id chunks; chunks that hit the 60 s limit are split to level 4."""
    def chunk(level, k):
        step = 4**(12 - level) * 2**35
        q = f"select * from gaiadr4.gaia_source where source_id >= {k*step} and source_id < {(k+1)*step} and " + CUTS.format(glim=glim)
        for _ in range(3):
            try: return tap(q, sync=False)
            except Exception: time.sleep(5)
        return None
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda k: (k, chunk(2, k)), range(192)))
    out = [d for _, d in res if d is not None]
    failed = [k for k, d in res if d is None]
    with ThreadPoolExecutor(3) as ex: out += [d for d in ex.map(lambda k: chunk(4, k), [k*16+j for k in failed for j in range(16)]) if d is not None]
    df = pd.concat(out, ignore_index=True).drop_duplicates("source_id")
    print(f"DR4 hits G<{glim}: {len(df)};  G<20.5: {(df.phot_g_mean_mag < 20.5).sum()};  failed level-2 chunks re-split: {failed}")
    return df

def ps1_motion(r):
    """Fit RA/Dec vs time to Pan-STARRS1 DR2 single-epoch detections (2009-2014) of each PS1 object near the
    back-propagated Gaia position; return the fit whose track passes closest to the Gaia DR4 J2017.5 position."""
    if r.dec < -30: return None
    c = np.cos(np.radians(r.dec))
    m = pd.read_csv(io.StringIO(S.get(PS1 + "/mean.csv", params={"ra": r.ra - r.pmra*5.5/3.6e6/c, "dec": r.dec - r.pmdec*5.5/3.6e6,
        "radius": 3/3600, "nDetections.gte": 1, "columns": "[objID,gMeanPSFMag,rMeanPSFMag]"}, timeout=90).text))
    best = None
    for o in m.objID:
        d = pd.read_csv(io.StringIO(S.get(PS1 + "/detection.csv", params={"objID": int(o), "columns": "[obsTime,ra,dec,psfFlux,psfQfPerfect]"}, timeout=90).text))
        d = d[(d.psfFlux > 0) & (d.psfQfPerfect > 0.85)]
        if len(d) < 5: continue
        t = ((d.obsTime - 57936.375) / 365.25).values; A = np.vstack([np.ones_like(t), t]).T; f = {}
        for nm, v in (("pmra", ((d.ra - r.ra) * c * 3.6e6).values), ("pmdec", ((d.dec - r.dec) * 3.6e6).values)):
            w = np.ones(len(t), bool)
            for _ in range(3):
                k, *_ = np.linalg.lstsq(A[w], v[w], rcond=None); s = max(1.4826 * np.median(np.abs((v - A @ k)[w])), 1.0); w = np.abs(v - A @ k) < 3 * s
            f[nm], f["off_" + nm] = k[1], k[0]
        f["off"] = np.hypot(f["off_pmra"], f["off_pmdec"])
        mm = m[m.objID == o].iloc[0]; f["g_r"] = mm.gMeanPSFMag - mm.rMeanPSFMag if mm.gMeanPSFMag > 0 and mm.rMeanPSFMag > 0 else np.nan
        if best is None or f["off"] < best["off"]: best = f
    return best

def main():
    if "--search" in sys.argv: search()
    cat = pd.read_csv(os.path.join(HERE, "catalog.csv"), dtype={"gaia_dr4_source_id": str})
    ids = ",".join(cat.gaia_dr4_source_id)
    g = tap(f"select source_id, ra, dec, l, b, phot_g_mean_mag, bp_rp, parallax, parallax_error, pmra, pmdec, pm, ruwe, unreliable_astrometry from gaiadr4.gaia_source where source_id in ({ids})")
    g["source_id"] = g.source_id.astype(str)
    rng = np.random.default_rng(1)
    rows = []
    for _, r in g.iterrows():
        s = r.parallax + r.parallax_error * rng.standard_normal(200000); v = 4.74 * r.pm / s[s > 0]
        rows.append({"source_id": r.source_id, "vperp": 4.74*r.pm/r.parallax, "vperp_lo": 4.74*r.pm/(r.parallax+r.parallax_error),
                     "P600": (v > 600).mean(), "P1000": (v > 1000).mean(), "MGmax": r.phot_g_mean_mag + 5*np.log10((max(r.parallax, 0) + 2*r.parallax_error)/100)})
    g = g.merge(pd.DataFrame(rows), on="source_id").merge(cat[["gaia_dr4_source_id", "verdict"]].rename(columns={"gaia_dr4_source_id": "source_id"}), on="source_id")
    cand = g[g.verdict.str.startswith("candidate")].copy()
    with ThreadPoolExecutor(4) as ex: fits = list(ex.map(ps1_motion, [r for _, r in cand.iterrows()]))
    cand["ps1_pm"] = [f"({f['pmra']:+.1f}, {f['pmdec']:+.1f})" if f else "no PS1 (dec < -30)" for f in fits]
    cand["ps1_track_off_mas"] = [round(f["off"]) if f else np.nan for f in fits]
    cand["ps1_g_r"] = [round(f["g_r"], 2) if f else np.nan for f in fits]
    cand["gaia_pm"] = [f"({a:+.1f}, {b:+.1f})" for a, b in zip(cand.pmra, cand.pmdec)]
    pd.set_option("display.width", 250)
    print(f"{len(g)} catalogue rows re-fetched from Gaia DR4; {len(cand)} candidates\n")
    print(cand.sort_values("P1000", ascending=False)[["source_id", "phot_g_mean_mag", "bp_rp", "b", "parallax", "parallax_error", "pm", "vperp_lo", "P600", "P1000", "MGmax", "gaia_pm", "ps1_pm", "ps1_track_off_mas", "ps1_g_r"]].round(2).to_string(index=False))
    k = g[g.verdict.str.contains("D6|LP 40-365")]
    print(f"\nKnown thermonuclear runaways recovered by the DR4 query: {len(k)}")
    print(k.sort_values("P1000", ascending=False)[["source_id", "phot_g_mean_mag", "P1000", "MGmax", "verdict"]].round(2).to_string(index=False))
    if "--spectra" in sys.argv: spectra_check(cat)

# Spectroscopic catalogues checked for archival spectra (VizieR; the CfA mirror was used because CDS was down).
SPEC_CATS = {"V/161/zcatdr1": "DESI DR1", "V/154/sdss16": "SDSS DR16", "V/162/dr11l": "LAMOST DR11 LRS", "V/162/dr11wdl": "LAMOST DR11 white dwarfs",
             "J/ApJS/204/5/table2": "Kleinman+2013 SDSS DR7 WDs", "J/MNRAS/455/3413/table6": "Kepler+2016 SDSS DR12 WDs", "J/MNRAS/455/3413/table7": "Kepler+2016 SDSS DR12 WDs",
             "J/MNRAS/469/2102/table1": "Anguiano+2017 SDSS DR12 WDs", "B/mk/mktypes": "Skiff spectral types"}
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

def spectra(r):
    hits = []
    for ep in (2000.0, 2016.0):
        dt = ep - 2017.5
        ra = r["ra_deg_J2017.5"] + r.pmra_masyr * dt / 3.6e6 / np.cos(np.radians(r["dec_deg_J2017.5"])); de = r["dec_deg_J2017.5"] + r.pmdec_masyr * dt / 3.6e6
        for cat, lab in SPEC_CATS.items():
            try: t = S.get(VIZ, params={"-source": cat, "-c": f"{ra:.6f}{de:+.6f}", "-c.rs": 2, "-out.add": "_r", "-out": "**", "-out.max": 3}, timeout=120).text
            except Exception as e: hits.append(f"{lab}: query failed ({e.__class__.__name__})"); continue
            L = [l for l in t.split("\n") if l.strip() and not l.startswith("#")]
            if len(L) < 4: continue
            row = dict(zip(L[0].split("\t"), L[3].split("\t")))
            if cat == "V/154/sdss16" and not row.get("zsp", "").strip(): continue   # photometry only, no spectrum
            keep = [k for k in ("Sp-ID", "zsp", "OType", "SubType", "z", "Class", "subClass", "SpType", "Type", "Teff", "logg", "Mass", "rv") if row.get(k, "").strip()]
            hits.append(f"{lab}: " + ", ".join(f"{k}={row[k].strip()}" for k in keep) + f" (r={row.get('_r', '').strip()}\" at J{ep:.0f})")
    return r.gaia_dr4_source_id, sorted(set(hits))

def spectra_check(cat):
    c = cat[cat.verdict.str.startswith(("candidate", "ruled out"))]
    with ThreadPoolExecutor(4) as ex: res = dict(ex.map(spectra, [r for _, r in c.iterrows()]))
    print(f"\nArchival spectra for the {len(c)} new candidates (verdict in catalog.csv):")
    for _, r in c.iterrows():
        h = res[r.gaia_dr4_source_id]
        print(f"  {r.gaia_dr4_source_id}  G={r.G:.2f}  {r.verdict}")
        for x in (h or ["no spectrum found"]): print(f"      {x}")

if __name__ == "__main__":
    main()
