#!/usr/bin/env python3
"""b3w10/lvf survey 2 (inside a Job): clip files (wave_in / WC_in): per file n, sr (file or matching *_out par.sr),
int-valued; exact-subset test vs the long recordings (same channel label); within-group simultaneity (lag of max xcorr
vs the group's first channel at 1 kHz). Usage: b3w10_lvf_survey2.py <srcdir> <out.json>"""
import sys, re, os, json
sys.path.insert(0, '/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005/tools/b3w1/pylib')
from pathlib import Path
import numpy as np, h5py, scipy.io as sio

S = Path(sys.argv[1]); OUT = sys.argv[2]
K = 3000.0 / 32768.0
def loadd(n):
    return np.asarray(sio.loadmat(S / n, variable_names=['data'])['data'], dtype=np.float64).ravel()
def out_sr(n):
    p = S / n
    if not p.exists():
        return None
    try:
        with h5py.File(p, 'r') as f:
            return float(f['par']['sr'][()].ravel()[0])
    except OSError:
        m = sio.loadmat(p, squeeze_me=True, struct_as_record=False)
        par = m.get('par')
        return float(par.sr) if par is not None and hasattr(par, 'sr') else ('nopar:' + ','.join(k for k in m if not k.startswith('__')))
def dec(x, k):
    n = x.size // k * k
    return x[:n].reshape(-1, k).mean(1)
def xlag(a, b, maxlag):
    a = (a - a.mean()) / (a.std() + 1e-12); b = (b - b.mean()) / (b.std() + 1e-12)
    n = min(a.size, b.size); a = a[:n]; b = b[:n]
    nfft = 1 << int(np.ceil(np.log2(2 * n)))
    c = np.fft.irfft(np.fft.rfft(a, nfft) * np.conj(np.fft.rfft(b, nfft)), nfft) / n
    lags = np.r_[0:maxlag + 1, -maxlag:0]
    vals = np.r_[c[:maxlag + 1], c[-maxlag:]]
    i = int(np.argmax(np.abs(vals))); return int(lags[i]), float(vals[i]), float(c[0])

files = sorted(p.name for p in S.iterdir() if p.suffix == '.mat')
rep = {"clips": {}, "groups": {}, "subset": [], "long": {}}
def group_of(n):
    m = re.fullmatch(r'(\d+)(_2)?wave_in_([A-Z]+)(\d+)\.mat', n)
    if m:
        return f"{m[1]}{m[2] or ''}wave_in", f"{m[3]}{m[4]}", m[1]
    m = re.fullmatch(r'WC_in_?(\d+)(_?)(newTJU-492|TJU-492|TJU-49|462_2|_a428|_b428|a428|b428|428|439|461|462)\.mat', n)
    if m:
        return f"WC_in:{m[3].lstrip('_')}", m[1], m[3]
    m = re.fullmatch(r'WC_in(\d+)_?(newTJU-492|462_2)\.mat', n)
    if m:
        return f"WC_in:{m[2]}", m[1], m[2]
    return None
unk = []
for n in files:
    if not (n.startswith('WC_in') or 'wave_in' in n):
        continue
    g = group_of(n)
    if g is None:
        unk.append(n); continue
    grp, ch, pat = g
    outn = n.replace('wave_in', 'wave_out').replace('WC_in', 'WC_out')
    try:
        m = sio.loadmat(S / n)
        keys = [k for k in m if not k.startswith('__')]
        d = np.asarray(m['data']).ravel()
        info = {"group": grp, "ch": ch, "n": int(d.size), "dtype": str(d.dtype), "keys": keys,
                "int": bool(np.all(d == np.round(d))), "min": float(d.min()), "max": float(d.max()),
                "uvgrid": bool(np.allclose(d * 32.768, np.round(d * 32.768), atol=1e-6)),
                "sr_file": float(np.asarray(m['sr']).ravel()[0]) if 'sr' in m else None, "sr_out": out_sr(outn), "out_file": outn if (S / outn).exists() else None}
    except Exception as e:
        info = {"group": grp, "ch": ch, "err": str(e)}
    rep["clips"][n] = info
    rep["groups"].setdefault(grp, []).append(n)
    print(n, info, flush=True)
rep["unmatched"] = unk
# long recordings
for n in files:
    m = re.fullmatch(r'(\d+)_(\d+)_([A-Z]+\d+)\.mat', n)
    if m:
        rep["long"].setdefault(f"{m[1]}_{m[2]}", []).append(m[3])
# simultaneity within group (first 120 s at 1 kHz, +-60 s)
for grp, ns in rep["groups"].items():
    ns = [n for n in ns if 'n' in rep["clips"][n]]
    if not ns:
        continue
    sr = rep["clips"][ns[0]].get("sr_file") or rep["clips"][ns[0]].get("sr_out")
    try:
        sr = float(sr)
    except Exception:
        sr = None
    if not sr:
        continue
    k = int(round(sr / 1000))
    ref = dec(loadd(ns[0])[: int(sr * 120)], k)
    for n in ns[1:]:
        x = dec(loadd(n)[: int(sr * 120)], k)
        lag, c, c0 = xlag(ref, x, 60000)
        rep["clips"][n]["lag_vs_first_ms"] = lag; rep["clips"][n]["corr_at_lag"] = c; rep["clips"][n]["corr_lag0"] = c0
        print("SIM", grp, n, lag, round(c, 3), round(c0, 3), flush=True)
# exact subset vs long recording, same label (UCLA wave_in groups)
def locate(clip, long_, sr):
    k = int(sr / 1000)
    A = dec(clip[: int(sr * 60)], k); B = dec(long_, k)
    a = (A - A.mean()) / (A.std() + 1e-12)
    nfft = 1 << int(np.ceil(np.log2(a.size + B.size)))
    c = np.fft.irfft(np.fft.rfft(B, nfft) * np.conj(np.fft.rfft(a, nfft)), nfft)[: B.size - a.size + 1]
    cs = np.r_[0, np.cumsum(B)]; cs2 = np.r_[0, np.cumsum(B * B)]; L = a.size
    mu = (cs[L:] - cs[:-L]) / L; var = (cs2[L:] - cs2[:-L]) / L - mu ** 2
    r = c / (L * np.sqrt(np.maximum(var, 1e-12)))
    i = int(np.argmax(r)); return i * k, float(r[i])
for grp, ns in rep["groups"].items():
    if 'wave_in' not in grp:
        continue
    pid = re.match(r'\d+', grp)[0]
    for n in ns:
        ch = rep["clips"][n].get("ch")
        cands = [rid for rid, chs in rep["long"].items() if rid.startswith(pid + '_') and ch in chs]
        for rid in cands:
            try:
                a = loadd(n); b = loadd(f"{rid}_{ch}.mat")
                s0, r = locate(a, b, 40000)
                res = {"clip": n, "long": f"{rid}_{ch}.mat", "coarse_start": s0, "coarse_r": r}
                if r > 0.8:
                    best = None
                    for s in range(max(0, s0 - 100), min(b.size - 1000, s0 + 100)):
                        e = np.max(np.abs(b[s:s + 100000] - a[:100000] * K))
                        if best is None or e < best[1]:
                            best = (s, e)
                    s = best[0]; n2 = min(a.size, b.size - s)
                    diff = np.abs(b[s:s + n2] - a[:n2] * K)
                    res.update(start=s, max_abs_diff_uV=float(diff.max()), frac_exact=float(np.mean(diff < 1e-6)), clip_inside=bool(s + a.size <= b.size),
                               first_bad=int(np.argmax(diff >= 1e-6)) if diff.max() >= 1e-6 else None)
                rep["subset"].append(res); print("SUBSET", res, flush=True)
            except Exception as e:
                print("subset err", n, rid, e, flush=True)
# unit database (DBfinal.mat, db2.mat): small per-unit fields only
def deref(f, ref):
    o = f[ref]
    v = o[()]
    if o.attrs.get('MATLAB_class', b'') == b'char':
        return ''.join(chr(c) for c in np.asarray(v).flatten(order='F'))
    if isinstance(v, np.ndarray) and v.dtype == object:
        return [deref(f, r) for r in v.flatten(order='F')]
    v = np.asarray(v)
    return v.ravel().tolist() if v.size <= 4 else f'array{list(v.shape)}'
for dbn, grp in (('DBfinal.mat', 'DBfinal'), ('db2.mat', 'db')):
    p = S / dbn
    if not p.exists():
        p = S / (dbn + '.part')
    if not p.exists():
        continue
    try:
        with h5py.File(p, 'r') as f:
            G = f[grp]; units = []
            nunit = G['patient'].shape[0]
            for i in range(nunit):
                u = {}
                for fld in ('patient', 'chan_num', 'SOZ_code', 'loc_code', 'T_LVF', 'long_unit', 'FP'):
                    if fld in G:
                        try:
                            u[fld] = deref(f, G[fld][i, 0])
                        except Exception as e:
                            u[fld] = f'err {e}'
                units.append(u)
            rep['db_' + grp] = units
            if 'inhib' in G:
                rep['db_' + grp + '_inhib'] = np.asarray(G['inhib'][()]).ravel().tolist()
            print('DB', dbn, nunit, units[:3], flush=True)
    except Exception as e:
        print('DB err', dbn, e, flush=True)
json.dump(rep, open(OUT, 'w'), indent=1, default=str)
print("SURVEY2_DONE")
