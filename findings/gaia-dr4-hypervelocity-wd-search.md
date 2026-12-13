---
id: gaia-dr4-hypervelocity-wd-search
name: "Gaia DR4 rerun of the hypervelocity white dwarf search: 22 new candidates"
batch_count: 22
short_description: "First Gaia DR4 search for white dwarfs flung from supernovae: 22 new fast candidates, none confirmed"
claim: "Rerunning the El-Badry et al. (2026) DR3 search for supernova-ejected hypervelocity white dwarfs on Gaia DR4 recovers 10 of the 13 runaways known to pass that search and adds 22 vetted candidates that were not in the DR3 sample; all 22 are candidates only, none is as secure as the known D6 stars, and most are probably ordinary halo white dwarfs."
claim_type: new discovery
status: candidate
kind: hypervelocity white dwarf candidates (possible D6 / thermonuclear supernova runaways)
moving: false

discoverer: "@ncvedi"
discovered_date: "2026-12-13"

viewer: data-plot

images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null

coords:
  ra_deg: 299.48224
  dec_deg: 6.20669
  epoch_mjd: 57936.375      # J2017.5, the Gaia DR4 reference epoch; lead object Gaia DR4 4297005000285733632, proper motion -29.4, -41.1 mas/yr

identifiers:
  - "Gaia DR4 4297005000285733632 (lead object)"
  - "Gaia DR3 4297005000285733632"
  - "Full list of 22 Gaia DR4 source IDs in findings/code/gaia-dr4-hypervelocity-wd-search/catalog.csv"

summary_rows:
  - label: search
    value: "El-Badry et al. 2026 cuts, unchanged, on Gaia DR4"
    dim: "G < 20.5, BP-RP < 0.5, pm > 50 mas/yr, RUWE < 1.4, v_perp > 600 and lower limit > 400 km/s"
  - label: DR4 hits
    value: "670 at G < 20.5 (1,974 at G < 21)"
    dim: "DR3 gave 92; 577 of the 670 lie within 10 deg of the Galactic plane"
  - label: known runaways recovered
    value: "10 of 13"
    dim: "D6-1, J1251-5059, J1311-1846 drop out (DR4 colour or parallax moved them past the cuts)"
  - label: new candidates
    value: "22 (9 at G < 20.5, 13 at 20.5-21)"
    dim: "reliable or independently confirmed motion, no blend, blue"
  - label: best P(v_perp > 1000 km/s)
    value: "0.51 (new) vs 0.80-1.00 for 6 of 8 recovered D6 stars"
    dim: "rough: Gaussian parallax, flat prior"

viewer_data:
  plot:
    mode: scatter
    x_label: "Gaia DR4 G (mag)"
    y_label: "P(v_perp > 1000 km/s) from the DR4 parallax"
    series:
      - label: "Known runaways recovered (El-Badry+2026 D6 and LP 40-365 stars)"
        points:
            - [16.987, 0.95]
            - [18.282, 1.0]
            - [19.082, 0.306]
            - [19.102, 0.32]
            - [20.054, 0.935]
            - [19.398, 0.224]
            - [20.488, 0.909]
            - [19.065, 0.861]
            - [19.456, 0.799]
            - [13.282, 0.0]
      - label: "El-Badry+2026 false positives recovered (spectroscopic WDs, main-sequence stars)"
        points:
            - [14.964, 0.0]
            - [10.784, 0.0]
            - [20.468, 0.545]
            - [20.121, 0.251]
            - [15.164, 0.0]
            - [20.353, 0.416]
            - [20.315, 0.588]
            - [19.799, 0.469]
            - [20.426, 0.439]
            - [18.796, 0.003]
            - [15.085, 0.0]
            - [14.299, 0.0]
            - [14.036, 0.0]
            - [19.966, 0.241]
            - [15.019, 0.0]
            - [20.423, 0.356]
            - [14.586, 0.0]
            - [20.464, 0.507]
            - [19.966, 0.362]
            - [14.444, 0.0]
            - [19.205, 0.157]
            - [19.571, 0.136]
      - label: "New DR4 candidates (this search)"
        points:
            - [20.818, 0.228]
            - [20.839, 0.227]
            - [19.735, 0.101]
            - [20.777, 0.278]
            - [20.593, 0.3]
            - [20.832, 0.303]
            - [20.849, 0.424]
            - [20.682, 0.451]
            - [20.84, 0.257]
            - [20.822, 0.429]
            - [20.495, 0.311]
            - [20.045, 0.419]
            - [19.202, 0.361]
            - [20.478, 0.509]
            - [20.938, 0.395]
            - [20.682, 0.347]
            - [20.453, 0.311]
            - [19.436, 0.337]
            - [20.872, 0.274]
            - [20.844, 0.276]
            - [19.254, 0.515]
            - [20.476, 0.29]

reproduce:
  command: "python3 findings/code/gaia-dr4-hypervelocity-wd-search/reproduce.py"
  files:
    - path: findings/code/gaia-dr4-hypervelocity-wd-search/catalog.csv
      label: "All 73 DR4 hits with reliable astrometry (plus 2 flagged but confirmed), with every check and the verdict"
    - path: findings/code/gaia-dr4-hypervelocity-wd-search/reproduce.py
      label: "Re-fetches every catalogue row from Gaia DR4 and Pan-STARRS DR2 and recomputes the numbers; --search reruns the full-sky query"
    - path: findings/code/gaia-dr4-hypervelocity-wd-search/reproduce_output.txt
      label: "Output of reproduce.py, run 2026-12-13"
  repo: null
  data_inputs: "Public archives only, via anonymous access: ESA Gaia archive TAP (gaiadr4.gaia_source, gaiadr4.dr3_neighbourhood, gaiadr3.gaia_source), MAST Pan-STARRS1 DR2 API (mean and detection tables), SIMBAD TAP (CfA mirror), VizieR J/MNRAS/508/3877 (CfA mirror)."

credit:
  observed_by: "ESA Gaia (DR4, DR3), Pan-STARRS1 (DR2)"
  measured_by: "@ncvedi (with AI coding agent assistance)"
  found_by: "@ncvedi"

data:
  survey: "Gaia DR4 + Gaia DR3 + Pan-STARRS1 DR2"
  release: "Gaia DR4 / Gaia DR3 / PS1 DR2"
  usage_rules: "Public archive data (ESA Gaia archive, MAST)."

known_check:
  date: "2026-12-13"
  sources:
    - "El-Badry et al. 2026 (arXiv:2606.11293), all 92 DR3 candidates and their classifications (Table A1), matched through gaiadr4.dr3_neighbourhood"
    - "arXiv listings and searches for hypervelocity / D6 / runaway white dwarf papers using Gaia DR4, through 2026-12-13"
    - "Skydex: all 846 merged findings and pull requests matching hypervelocity, runaway, white dwarf, D6, thermonuclear, El-Badry (2026-12-13)"
    - "SIMBAD 10 arcsec cones at the J2000 positions (CfA mirror, 2026-12-13)"
    - "Gentile Fusillo et al. 2021 Gaia white dwarf catalogue (VizieR J/MNRAS/508/3877, 5 arcsec at J2016)"
  result: "No Gaia DR4 version of this search on arXiv or Skydex. None of the 22 candidates is in the El-Badry et al. 2026 sample. 14 are listed in SIMBAD as white dwarfs or white dwarf candidates (5 with type WD*, which usually means a spectrum exists), 1 as a high proper motion star, 7 have no SIMBAD entry; 7 are in the Gentile Fusillo 2021 catalogue. None is listed as a hypervelocity or runaway star."

reported_to: "not yet"
---

## Evidence

- **Search.** The El-Badry et al. (2026) ADQL query was run unchanged on `gaiadr4.gaia_source` over the whole sky (written division-free because DR4 has rows where `parallax + parallax_error = 0`; identical for positive parallax). The anonymous ESA archive stops jobs after 60 s, so the sky was split into 192 HEALPix source-ID chunks, and the 8 densest (Galactic bulge and plane) into 128 smaller ones. All chunks completed.
- **Known-object recovery.** DR4 recovers 10 of the 13 thermonuclear runaways that the DR3 search found (D6-2, D6-3, J0546+0836, J0812-5943, J0927-6335, J1235-3752, J1332-3541, J1949+0745 and the LP 40-365 stars J1109+0001, J1825-3757). D6-1 and J1251-5059 now have BP-RP of 0.51 instead of below 0.5, and J1311-1846 fails the velocity cuts. Only 33 of the 92 DR3 candidates pass in DR4, because better parallaxes remove many false positives.
- **Independent motions.** For every candidate north of Dec -30, proper motion was refitted from Pan-STARRS1 single-epoch detections (2009-2014), which share no data with Gaia. The method reproduces D6-2 (PS1 +102, +240 vs Gaia +98, +240 mas/yr), D6-3 and J0546+0836. 17 of the 22 candidates have a PS1 track that matches the Gaia motion and passes within 150 mas of the DR4 position. 5 are south of Pan-STARRS.
- **What the checks removed.** Of the 38 new hits with reliable DR4 astrometry, 15 were rejected. 7 sit within 2 arcsec of a brighter Gaia source, which contaminates the BP/RP colour (BP/RP flux excess 6-32, against about 2 for clean sources). 3 share their motion with a brighter neighbour 0.6-1.0 arcsec away. One of these is Gaia DR4 3671649176347371904, whose neighbour's parallax gives v_perp of about 400 km/s, not 1000 or more. 5 have motions that Pan-STARRS does not confirm. The most dramatic raw hits, with v_perp lower limits of 1,000-1,200 km/s, all fell in these groups.
- Gaia flags 619 of the 637 new hits at G < 20.5 as `unreliable_astrometry`. Almost all lie in the bulge and the plane. Of the 13 flagged hits at |b| > 10 deg in Pan-STARRS coverage, 2 have motions that PS1 confirms and no neighbour within 3 arcsec, and they are kept as candidates. All 13 known runaways have the flag unset.

## Measured

Tier A: the 9 new candidates that pass the original G < 20.5 cut (Gaia DR4; PS1 = Pan-STARRS1 refit):

| Gaia DR4 source_id | G | BP-RP | b (deg) | parallax (mas) | pm (mas/yr) | Gaia pm vs PS1 pm (mas/yr) | SIMBAD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4297005000285733632 | 19.20 | 0.04 | -11.8 | 0.26 +- 0.27 | 50.5 | (-29.4, -41.1) vs (-29.7, -48.2) | PM* only |
| 753282258074487680 | 19.25 | 0.29 | +55.7 | 0.02 +- 0.38 | 56.9 | (-55.7, -11.5) vs (-44.8, -5.4) | GALEX J101416.9+345514, WD* |
| 6314180989790944128 | 19.44 | -0.21 | +35.2 | 0.36 +- 0.25 | 61.0 | (-40.7, -45.5) vs (-24.6, -49.1) | GALEX J152259.3-132645, WD? |
| 1021962763431473280 | 19.73 | -0.41 | +47.0 | 0.75 +- 0.23 | 96.7 | (-14.9, -95.5) vs (-16.6, -89.8) | GALEX J095247.5+560722, WD? |
| 2745639242188524416 | 20.05 | -0.07 | -54.2 | 0.36 +- 0.49 | 89.0 | (+15.6, -87.6) vs (+2.7, -88.0) | GALEX J000532.0+065524, WD? |
| 6216585421427829248 | 20.45 | 0.11 | +26.3 | 0.62 +- 0.48 | 99.5 | no PS1 coverage | WD? |
| 2443123701731035776 | 20.48 | 0.48 | -65.2 | -0.04 +- 0.81 | 61.5 | (+18.2, -58.8) vs (+17.9, -62.4) | SDSS J000120.42-052140.9, WD* |
| 4701640917282015104 | 20.48 | -0.04 | -52.5 | 0.28 +- 0.35 | 79.8 | no PS1 coverage | WD? |
| 2701128881192428800 | 20.49 | 0.07 | -32.2 | 0.75 +- 0.57 | 120.3 | (-34.3, -115.3) vs (-35.1, -115.6) | WD? |

753282258074487680 and 2443123701731035776 carry the DR4 `unreliable_astrometry` flag. Their motions are confirmed by Pan-STARRS. Tier B (13 candidates at 20.5 < G < 21) and every rejected hit, with all checks, are in `catalog.csv`.

## Inferred

- v_perp = 4.74 pm / parallax. P(v_perp > 600) and P(v_perp > 1000 km/s) come from a Gaussian parallax likelihood with a flat prior on positive parallax. This is a rough, prior-dependent number for ranking only, not a significance. On the same scale, 6 of the 8 recovered D6 stars have P(> 1000) = 0.80-1.00. The recovered DR3 false positives (spectroscopic white dwarfs) have 0.14-0.59, and the best new candidates have 0.29-0.51. The new list therefore looks like the DR3 false positives, not like the confirmed D6 stars.
- An upper limit on absolute magnitude at the 2-sigma parallax upper limit puts two candidates above the normal white dwarf sequence: 4297005000285733632 (M_G < 8.7) and 753282258074487680 (M_G < 8.7). D6 stars sit there, between the white dwarf and main sequences. So do hot subdwarfs and blue horizontal-branch stars in the halo. 4297005000285733632 is also missing from the Gentile Fusillo white dwarf catalogue, which excludes overluminous objects.

## Confidence

Candidates only. The motions are secure for the 17 candidates that Pan-STARRS confirms. The velocities are not: every candidate's parallax is consistent with zero or within about 2 sigma of it, so each could be an ordinary halo white dwarf with an overestimated distance. In the DR3 search, 45 of 92 candidates turned out to be such white dwarfs. Our judgment, not a computed probability, is that most of these 22 are too. A spectrum (radial velocity and atmosphere: C/O-dominated or DA) is needed to confirm or reject each one.

## Left out

- The 619 new hits that Gaia flags as unreliable astrometry, apart from the 2 described above. 577 of the 670 hits at G < 20.5 lie within 10 deg of the plane, mostly toward the bulge, where crowding produces spurious motions. The full 1,974-row hit list is kept with the code, not in this entry.
- 3 bright (G 14-15) hits with precise parallaxes and v_perp 600-700 km/s: Gaia DR4 2375754498288911104, 4900121354714539136 (the known hot subdwarf EC 00179-6503) and 5909910016173177984. These are halo stars like the bright main-sequence false positives of the DR3 search, not D6 candidates.
- Archival spectra (SDSS DR17, DESI DR1) could not be checked: the NOIRLab Data Lab archive was down during this work. VizieR at CDS was also down, so the CfA mirror was used.
- The El-Badry et al. colour cut BP-RP < 0.5 was kept unchanged. In DR4 it drops two known cool D6 stars, so a DR4 search should probably use 0.55-0.6. That was not run here.

## Open questions

- Spectra of the Tier A candidates, starting with 4297005000285733632 and 753282258074487680 (overluminous) and 4701640917282015104 (highest velocity probability, no independent motion yet). A radial velocity of several hundred km/s or more, or a C/O-dominated atmosphere, would point to a supernova runaway. An ordinary DA spectrum with a small radial velocity would reject the candidate.
- The SDSS and DESI spectra that may already exist for the 5 candidates that SIMBAD lists as WD*.
- Independent motions for the 5 southern candidates (SkyMapper, DES/DELVE or NSC epochs).

## Reproduce

`python3 findings/code/gaia-dr4-hypervelocity-wd-search/reproduce.py` (needs requests, pandas, numpy) re-fetches every catalogue row from the Gaia DR4 archive and Pan-STARRS DR2 and prints the velocity probabilities, magnitude limits and PS1 motion checks. `--search` also reruns the full-sky query, which takes 30-40 minutes. Its output from 2026-12-13 is in `reproduce_output.txt`.

## Corrections

None yet.
