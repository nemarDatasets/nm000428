"""d3-zen-lvf-seizures (Zenodo 10.5281/zenodo.1245217, CC-BY-4.0; Elahian et al., Ann Neurol 2018;84:588-600,
doi:10.1002/ana.25325) -> BIDS-iEEG.

Source signal files (one MATLAB vector `data` per microelectrode channel):
  * <pat>_<rec>_<label>.mat  : long peri-ictal recordings of UCLA patients 487, 488, 489 (article: "45- to 60-minute
    peri-ictal LFP recordings ... available for a subset of the patients (487, 488, 489)"). float64 values on a
    1000/32768 uV grid, saturating at +-2999.9 -> written as INT_32 counts with resolution 1000/32768 uV (lossless).
    Sampling rate 40 kHz: article (Atlas/Neuralynx, 40k samples/s) and the release scripts clipProcess_487_038/044,
    488_010, 489_000.m (Fs = 40000); every channel of a recording has the same length.
  * <pat>[_2]wave_in_<label>.mat, WC_in*.mat : Wave_clus input clips (data [+ sr]). Values are written unchanged as integer
    counts (INT_16/INT_32) or, for the float clips on the uV grid, as INT_32 counts of 1000/32768 uV. Clips that are an
    exact copy of a stretch of a long recording (verified sample by sample in survey2: clip * 3000/32768 == long uV) are
    not written again. Sampling rate: `sr` in the file, else par.sr of the matching Wave_clus output file (*_out).
    Clips of a group are merged into one recording only when they have the same length and are simultaneous
    (lag 0 of the cross-correlation with the group's first channel, survey2); otherwise one recording per clip.
Usage: LVF_SURVEY=<survey2.json> python b3w10_convert_lvf.py <zenodo dir> <bids root>"""
import json, os, re, sys, shutil, glob
import numpy as np, scipy.io as sio
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w10_common import wtsv, wjson, sha256_file, mat_strings, flag_strings, CH_COLS
from b3w3_common import bv_name

SRC, OUT = sys.argv[1], sys.argv[2]
SV = json.load(open(os.environ["LVF_SURVEY"]))
UV = 1000.0 / 32768.0
CNT_UV = 3000.0 / 32768.0
# article (Elahian et al. 2018, figure legends) abbreviations; others are left n/a
ANAT = {"LA": "left amygdala", "LAH": "left anterior hippocampus", "LEC": "left entorhinal cortex", "LMH": "left middle hippocampus",
        "LPH": "left posterior hippocampus", "RA": "right amygdala", "RAH": "right anterior hippocampus", "REC": "right entorhinal cortex",
        "RMH": "right middle hippocampus", "RPH": "right posterior hippocampus", "LPHG": "left parahippocampal gyrus"}
# WC_in group suffix -> (subject label, seizure label as in the file names)
WCG = {"WC_in:428": ("428", "sz"), "WC_in:a428": ("428", "a"), "WC_in:b428": ("428", "b"), "WC_in:_a428": ("428", "a"), "WC_in:_b428": ("428", "b"),
       "WC_in:439": ("439", "sz"), "WC_in:461": ("461", "sz"), "WC_in:462": ("462", "sz1"), "WC_in:462_2": ("462", "sz2"),
       "WC_in:TJU-49": ("TJ049", "sz1"), "WC_in:TJU-492": ("TJ049", "sz2"), "WC_in:newTJU-492": ("TJ049", "sz2new")}
report = {"recordings": [], "skipped_clips": [], "not_converted": [], "privacy_flags": []}


def write_bv(D, stem, cols, sfreq, names, res, units, fmt, sidecar, ch_extra, comment):
    """cols: list of 1-D integer arrays (equal length). MULTIPLEXED, written in chunks."""
    os.makedirs(D, exist_ok=True)
    n = cols[0].size; nch = len(cols)
    assert all(c.size == n for c in cols)
    dt = {"INT_16": "<i2", "INT_32": "<i4"}[fmt]
    base = os.path.join(D, stem + "_ieeg")
    with open(base + ".eeg", "wb") as fh:
        step = 4_000_000
        for s in range(0, n, step):
            blk = np.empty((min(step, n - s), nch), dtype=dt)
            for j, c in enumerate(cols):
                blk[:, j] = c[s:s + step]
            fh.write(blk.tobytes())
    L = ["Brain Vision Data Exchange Header File Version 1.0", f"; {comment}", "", "[Common Infos]", "Codepage=UTF-8",
         f"DataFile={stem}_ieeg.eeg", f"MarkerFile={stem}_ieeg.vmrk", "DataFormat=BINARY", "DataOrientation=MULTIPLEXED",
         f"NumberOfChannels={nch}", f"SamplingInterval={1e6 / sfreq!r}", "", "[Binary Infos]", f"BinaryFormat={fmt}", "", "[Channel Infos]"]
    for i in range(nch):
        L.append(f"Ch{i + 1}={bv_name(names[i])},,{res[i]!r},{units[i]}")
    open(base + ".vhdr", "w", encoding="utf-8").write("\n".join(L) + "\n")
    open(base + ".vmrk", "w", encoding="utf-8").write("\n".join(["Brain Vision Data Exchange Marker File, Version 1.0", "", "[Common Infos]",
         "Codepage=UTF-8", f"DataFile={stem}_ieeg.eeg", "", "[Marker Infos]", "Mk1=New Segment,,1,1,0"]) + "\n")
    rows = []
    for i, c in enumerate(names):
        r = {"name": c, "type": "SEEG", "units": units[i] if units[i] != "n/a" else "n/a", "low_cutoff": "n/a", "high_cutoff": "n/a",
             "sampling_frequency": sfreq, "reference": "n/a", "group": re.sub(r"\d+$", "", c), "status": "good", "status_description": "n/a", "description": "n/a"}
        r.update(ch_extra[i])
        rows.append(r)
    cols_out = CH_COLS + [k for k in rows[0] if k not in CH_COLS]
    wtsv(os.path.join(D, stem + "_channels.tsv"), cols_out, [[r.get(k, "n/a") for k in cols_out] for r in rows])
    sc = dict(sidecar)
    sc.update(SamplingFrequency=sfreq, RecordingDuration=round(n / sfreq, 6), RecordingType="continuous", SEEGChannelCount=nch,
              ECOGChannelCount=0, EEGChannelCount=0, MiscChannelCount=0, TriggerChannelCount=0)
    wjson(base + ".json", sc)
    # read-back check through MNE (first and last 20000 samples)
    import mne
    rr = mne.io.read_raw_brainvision(base + ".vhdr", preload=False, verbose="error")
    ok = rr.n_times == n and len(rr.ch_names) == nch
    for sl in (slice(0, min(n, 20000)), slice(max(0, n - 20000), n)):
        A = rr.get_data(start=sl.start, stop=sl.stop)
        for j in range(nch):
            exp = cols[j][sl].astype(np.float64) * res[j]
            got = A[j]
            m = np.abs(exp) > 0
            if m.any():
                f = np.median(got[m] / exp[m])
                ok = ok and np.allclose(got, f * exp, rtol=1e-6, atol=1e-15)
    return {"n_samples": int(n), "sfreq": sfreq, "n_channels": nch, "duration_s": n / sfreq, "roundtrip_ok": bool(ok)}


def sidecar(desc, task_desc):
    return {"TaskName": "seizure", "TaskDescription": task_desc, "Instructions": "n/a",
            "InstitutionName": "University of California, Los Angeles (UCLA) or Thomas Jefferson University (TJU); see README",
            "Manufacturer": "Neuralynx (UCLA: Atlas system, 40 kS/s per the article); see README",
            "PowerLineFrequency": 60, "SoftwareFilters": "n/a",
            "HardwareFilters": {"Article": {"Description": "wide bandwidth 0.001-8 kHz (Atlas) or 0.001-6 kHz (Cheetah / NeuroPort) per the article; per-recording settings not released"}},
            "iEEGReference": "n/a (not stated in the release or the article)",
            "iEEGPlacementScheme": "Behnke-Fried combined macro-/micro-depth electrodes in mesial temporal structures (article); microelectrode (microwire) LFP channels only",
            "iEEGElectrodeGroups": "Channel label prefix = depth electrode (e.g. LA, LAH, LEC); trailing number = microwire on that electrode",
            "ElectricalStimulation": False, "RecordingDescription": desc}


scans = {}
runs = {}


def next_run(sub, acq):
    runs[(sub, acq)] = runs.get((sub, acq), 0) + 1
    return runs[(sub, acq)]


def chan_key(c):
    m = re.fullmatch(r"([A-Z]+)(\d+)", c)
    return (m[1], int(m[2])) if m else (c, 0)


# ---- 1. long peri-ictal recordings ----
longs = {}
for p in sorted(glob.glob(os.path.join(SRC, "*.mat"))):
    m = re.fullmatch(r"(\d{3})_(\d{3})_([A-Z]+\d+)\.mat", os.path.basename(p))
    if m:
        longs.setdefault((m[1], m[2]), []).append(m[3])
for (pat, rec), chs in sorted(longs.items()):
    chs = sorted(chs, key=chan_key)
    cols = []; okchs = []
    for c in chs:
        try:
            d = np.asarray(sio.loadmat(os.path.join(SRC, f"{pat}_{rec}_{c}.mat"), variable_names=["data"])["data"], dtype=np.float64).ravel()
        except Exception as e:
            report["not_converted"].append({"file": f"{pat}_{rec}_{c}.mat", "reason": f"unreadable MAT file as released (scipy: {e}); md5 matches Zenodo"})
            continue
        k = np.round(d * 32.768)
        assert np.array_equal(k * UV, d) or np.max(np.abs(k * UV - d)) < 1e-9, (pat, rec, c)
        cols.append(k.astype(np.int32)); okchs.append(c); del d, k
    chs = okchs
    sub = f"sub-{pat}"; run = next_run(sub, "periictal")
    stem = f"{sub}_task-seizure_acq-periictal_run-{run}"
    r = write_bv(os.path.join(OUT, sub, "ieeg"), stem, cols, 40000.0, chs, [UV] * len(chs), ["µV"] * len(chs), "INT_32",
                 sidecar(f"Long peri-ictal microelectrode LFP recording {pat}_{rec} (release file prefix) containing a spontaneous LVF-onset seizure (article: 45-60 min peri-ictal recordings of patients 487, 488, 489).",
                         "Spontaneous low-voltage fast (LVF) onset seizure recorded during intracranial monitoring for epilepsy surgery evaluation; peri-ictal recording."),
                 [{"description": f"microelectrode LFP; {ANAT.get(re.sub(r'[0-9]+$', '', c), 'region not stated in the article')}"} for c in chs],
                 f"b3w10_convert_lvf.py: Zenodo 1245217 {pat}_{rec}_<label>.mat, values = INT_32 counts x 1000/32768 uV (lossless)")
    r.update(sub=sub, stem=stem, kind="periictal", source_recording=f"{pat}_{rec}", channels=chs, source=[f"{pat}_{rec}_{c}.mat" for c in chs])
    report["recordings"].append(r); print(stem, {k: v for k, v in r.items() if k not in ('channels', 'source')}, flush=True)
    scans.setdefault(sub, []).append([f"ieeg/{stem}_ieeg.vhdr", "n/a", f"{pat}_{rec}", "periictal (long recording)", "n/a"])
    del cols

# ---- 2. clips ----
redundant = {s["clip"]: s for s in SV.get("subset", []) if s.get("frac_exact") == 1.0 and s.get("clip_inside")}
clips = SV["clips"]
for grp, names in sorted(SV["groups"].items()):
    infos = [(n, clips[n]) for n in names if "n" in clips[n]]
    bad = [n for n in names if "n" not in clips[n]]
    for n in bad:
        try:
            w = [(a, list(b), c) for a, b, c in sio.whosmat(os.path.join(SRC, n))]
        except Exception as e:
            w = str(e)
        report["not_converted"].append({"file": n, "reason": f"no 'data' vector and no sampling rate (variables: {w}; no Wave_clus output for this group)"})
    if grp.startswith("WC_in:"):
        if grp not in WCG:
            for n, _ in infos:
                report["not_converted"].append({"file": n, "reason": f"unknown group {grp}"})
            continue
        pat, szl = WCG[grp]
    else:
        m = re.fullmatch(r"(\d+)(_2)?wave_in", grp)
        pat = m[1]; szl = "wclip2" if m[2] else "wclip1"
    sub = f"sub-{pat}"
    keep = []
    # one recording per group -> one sampling rate: the unique sr found in the group (clip file sr or Wave_clus output par.sr)
    gsr = set()
    for n, i in infos:
        for v in (i.get("sr_file"), i.get("sr_out")):
            try:
                gsr.add(float(v))
            except (TypeError, ValueError):
                pass
    if not gsr and grp == "WC_in:newTJU-492":
        for q in sorted(glob.glob(os.path.join(SRC, "WC-out_*newTJU-492.mat"))):
            try:
                m_ = sio.loadmat(q, squeeze_me=True, struct_as_record=False); gsr.add(float(m_["par"].sr))
            except Exception:
                pass
    report.setdefault("group_sr", {})[grp] = sorted(gsr)
    for n, i in infos:
        if n in redundant:
            report["skipped_clips"].append({"file": n, "identical_to": redundant[n]["long"], "start_sample": redundant[n]["start"]}); continue
        sr = i.get("sr_file") or i.get("sr_out")
        try:
            sr = float(sr)
        except (TypeError, ValueError):
            sr = None
        if not sr and len(gsr) == 1:
            sr = next(iter(gsr))
        if not sr:
            report["not_converted"].append({"file": n, "reason": f"no sampling rate (no sr in file, Wave_clus output: {i.get('sr_out')})"}); continue
        keep.append((n, i, sr))
    # sub-group: same length + same sr + simultaneous with the group's first channel (lag 0, |r| >= 0.5) -> merged
    buckets = {}
    for n, i, sr in keep:
        sim = (i.get("lag_vs_first_ms") is None) or (i.get("lag_vs_first_ms") == 0 and abs(i.get("corr_at_lag", 0)) >= 0.5)
        key = (i["n"], sr, "sim" if sim else n)
        buckets.setdefault(key, []).append((n, i, sr))
    for (nn, sr, tag), items in sorted(buckets.items(), key=lambda kv: (kv[0][1], str(kv[0][2]), kv[0][0])):
        items = sorted(items, key=lambda t: chan_key(t[1]["ch"]) if not t[1]["ch"].isdigit() else ("", int(t[1]["ch"])))
        cols, chs, res, units, extra = [], [], [], [], []
        for n, i, _ in items:
            d = np.asarray(sio.loadmat(os.path.join(SRC, n), variable_names=["data"])["data"]).ravel()
            ch = i["ch"] if not i["ch"].isdigit() else f"CSC{int(i['ch'])}"
            if i.get("int"):
                cols.append(d.astype(np.int32)); r_, u_ = 1.0, "n/a"
                cdesc = "Wave_clus input clip; integer A/D counts as released (scale to uV not stated)"
                if grp.endswith("wave_in"):
                    cdesc = "Wave_clus input clip; integer A/D counts as released (other clips of this patient equal counts x 3000/32768 uV of the long recording; not verifiable for this one)"
            elif i.get("uvgrid"):
                k = np.round(np.asarray(d, dtype=np.float64) * 32.768)
                assert np.max(np.abs(k * UV - d)) < 1e-9, n
                cols.append(k.astype(np.int32)); r_, u_ = UV, "µV"
                cdesc = "Wave_clus input clip; float values on a 1000/32768 uV grid (written losslessly as counts x 1000/32768 uV)"
            else:
                report["not_converted"].append({"file": n, "reason": "non-integer values off the uV grid"}); continue
            chs.append(ch); res.append(r_); units.append(u_)
            extra.append({"description": cdesc + f"; source {n}" + (f"; {ANAT[re.sub(r'[0-9]+$', '', ch)]}" if re.sub(r'[0-9]+$', '', ch) in ANAT else "")})
        if not cols:
            continue
        # unique names
        assert len(set(chs)) == len(chs), chs
        fmt = "INT_16" if all(c.min() >= -32768 and c.max() <= 32767 for c in cols) else "INT_32"
        run = next_run(sub, "clip")
        stem = f"{sub}_task-seizure_acq-clip_run-{run}"
        r = write_bv(os.path.join(OUT, sub, "ieeg"), stem, cols, sr, chs, res, units, fmt,
                     sidecar(f"Wave_clus input clip(s) of a spontaneous LVF-onset seizure; release group '{grp}' (seizure label from file names: {szl}).",
                             "Spontaneous low-voltage fast (LVF) onset seizure recorded during intracranial monitoring for epilepsy surgery evaluation; seizure clip used for spike sorting."),
                     extra, f"b3w10_convert_lvf.py: Zenodo 1245217 group {grp}; values unchanged ({fmt})")
        r.update(sub=sub, stem=stem, kind="clip", group=grp, seizure_label=szl, channels=chs, source=[t[0] for t in items])
        report["recordings"].append(r); print(stem, {k: v for k, v in r.items() if k not in ('channels', 'source')}, flush=True)
        scans.setdefault(sub, []).append([f"ieeg/{stem}_ieeg.vhdr", "n/a", grp.replace("WC_in:", "WC_in*"), f"clip ({szl})", ";".join(t[0] for t in items)])
        del cols

for sub, rows in scans.items():
    wtsv(os.path.join(OUT, sub, f"{sub}_scans.tsv"), ["filename", "acq_time", "source_group", "segment", "source_files"], rows)
wjson(os.path.join(OUT, "scans.json"), {"source_group": {"Description": "Release file prefix (recording id <patient>_<recording> for long recordings; Wave_clus clip group for clips)"},
                                        "segment": {"Description": "periictal = long peri-ictal recording; clip = Wave_clus input clip (seizure label from the release file names)"},
                                        "source_files": {"Description": "Release .mat files merged into this recording (clips); n/a = <source_group>_<channel>.mat"}})

# ---- 3. sourcedata: every release file except the signal .mat written above (lossless), the exact-copy clips and the unit databases ----
converted = set(f for r in report["recordings"] for f in r["source"])
skipped = set(s["file"] for s in report["skipped_clips"])
SD = os.path.join(OUT, "sourcedata", "zenodo-1245217"); os.makedirs(SD, exist_ok=True)
left = {"converted_losslessly_not_copied": sorted(converted), "exact_copies_not_copied": sorted(skipped), "unit_databases_left_on_zenodo": []}
strings = set()
for p in sorted(glob.glob(os.path.join(SRC, "*"))):
    b = os.path.basename(p)
    if b in converted or b in skipped or b.endswith(".part") or b.endswith(".done") or os.path.isdir(p):
        continue
    if b in ("db2.mat", "DBfinal.mat"):
        left["unit_databases_left_on_zenodo"].append(b); continue
    dst = os.path.join(SD, b.replace(" ", "_"))
    shutil.copy(p, dst)
    if b.endswith(".mat"):
        try:
            strings |= mat_strings(p)
        except Exception:
            pass
report["sourcedata_policy"] = left
report["privacy_flags"] = flag_strings(strings)
os.makedirs(os.path.join(OUT, "code"), exist_ok=True)
for fn in ("b3w10_convert_lvf.py", "b3w10_finalize_lvf.py", "b3w10_lvf_survey2.py", "b3w10_common.py", "b3w3_common.py"):
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)
    if os.path.exists(src):
        shutil.copy(src, os.path.join(OUT, "code", fn))
shutil.copy(os.environ["LVF_SURVEY"], os.path.join(OUT, "code", "survey2.json"))
json.dump(report, open(os.path.join(OUT, "code", "conversion_report.json"), "w"), indent=1, default=str)
R = report["recordings"]
print(json.dumps({"recordings": len(R), "subjects": sorted({r['sub'] for r in R}), "hours": sum(r["duration_s"] for r in R) / 3600,
                  "rt_all": all(r["roundtrip_ok"] for r in R), "skipped": len(report["skipped_clips"]), "not_converted": report["not_converted"][:50],
                  "privacy_flags_n": len(report["privacy_flags"])}, indent=1, default=str))
print("CONVERT_DONE")
