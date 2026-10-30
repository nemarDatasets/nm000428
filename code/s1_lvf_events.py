#!/usr/bin/env python3
"""LVF onset events for the peri-ictal recordings of nm000428 (Zenodo 1245217, Elahian et al. 2018).

Source of the times: the release's unit database db2.mat (5.3 GB, not redistributed in nm000428; on Zenodo,
doi:10.5281/zenodo.1245217), structure `db`, field `T_LVF` = [LVF start, LVF end] in seconds from the first sample of
the long recording (release script addLVFDB2.m: "T_raw : start and end of LVF [s]"). Which db rows belong to which long
recording is taken from the release scripts clipProcess_<recording>.m, which load that recording and cut
`data(1, Fs*lvf(1):Fs*lvf(2))` with `lvf = db.T_LVF(1,cc)` for `cc` in `loc`:
  clipProcess_487_038.m loc = 114:125, clipProcess_487_044.m loc = 126:147,
  clipProcess_488_010.m loc = 148:167, clipProcess_489_000.m loc = 168:193 (MATLAB 1-based rows).
The nm000428 peri-ictal runs hold each long recording from its first sample (b3w10_convert_lvf.py), so onset = T_LVF(1).
One row per db unit (sorted unit): the LVF window the authors marked for that unit. 489_030 has no such script: no events.
Usage: s1_lvf_events.py <db2.mat> <bids_root>   (writes sub-<p>/ieeg/<stem>_events.tsv and task-seizure_events.json)
"""
import sys, os, json
import numpy as np, h5py

DB, ROOT = sys.argv[1], sys.argv[2]
MAP = {  # recording -> (script, first row, last row) ; BIDS stem
    "487_038": ("clipProcess_487_038.m", 114, 125, "sub-487/ieeg/sub-487_task-seizure_acq-periictal_run-1"),
    "487_044": ("clipProcess_487_044.m", 126, 147, "sub-487/ieeg/sub-487_task-seizure_acq-periictal_run-2"),
    "488_010": ("clipProcess_488_010.m", 148, 167, "sub-488/ieeg/sub-488_task-seizure_acq-periictal_run-1"),
    "489_000": ("clipProcess_489_000.m", 168, 193, "sub-489/ieeg/sub-489_task-seizure_acq-periictal_run-1"),
}
FS = 40000.0
f = h5py.File(DB, "r"); S = f["db"]


def cell(name):
    out = []
    for r in S[name][()].ravel(order="F"):
        v = np.asarray(f[r][()])
        out.append(v.astype(float).ravel() if v.dtype.kind in "fiub" else np.array([]))
    return out


T, CH, LOC, SOZ, PAT = (cell(k) for k in ("T_LVF", "chan_num", "loc_code", "SOZ_code", "patient"))
summary = {}
for rec, (script, a, b, stem) in MAP.items():
    vhdr = os.path.join(ROOT, stem + "_ieeg.vhdr")
    js = json.load(open(os.path.join(ROOT, stem + "_ieeg.json")))
    dur = float(js["RecordingDuration"])
    rows = []
    pats = set()
    for i in range(a - 1, b):
        t = T[i]
        if t.size < 2:
            continue
        on, off = float(t[0]), float(t[1])
        assert 0 <= on < off <= dur, (rec, i + 1, on, off, dur)
        pats.add(int(PAT[i][0]))
        rows.append((on, off - on, int(round(on * FS)), "LVF", i + 1, int(CH[i][0]) if CH[i].size else "n/a",
                     int(LOC[i][0]) if LOC[i].size else "n/a", int(SOZ[i][0]) if SOZ[i].size else "n/a"))
    assert len(pats) == 1, (rec, pats)
    rows.sort()
    with open(os.path.join(ROOT, stem + "_events.tsv"), "w") as o:
        o.write("onset\tduration\tsample\ttrial_type\tdb_row\tdb_chan_num\tdb_loc_code\tdb_soz_code\n")
        for r in rows:
            o.write("%.4f\t%.4f\t%d\t%s\t%d\t%s\t%s\t%s\n" % r)
    summary[rec] = dict(stem=stem, rows=len(rows), db_patient=pats.pop(), first_onset=rows[0][0],
                        last_onset=rows[-1][0], recording_duration_s=dur, script=script)
json.dump({
    "onset": {"Description": "LVF start of one sorted unit's LVF window: db2.mat db.T_LVF(1), seconds from the first sample of the run", "Units": "s"},
    "duration": {"Description": "db.T_LVF(2) - db.T_LVF(1) (end of the LVF window marked for that unit)", "Units": "s"},
    "sample": {"Description": "round(onset x 40000), 0-based"},
    "trial_type": {"Description": "Event type", "Levels": {"LVF": "low-voltage fast activity window of a spontaneous LVF-onset seizure, as marked by the authors per unit (db2.mat T_LVF)"}},
    "db_row": {"Description": "row (1-based) of the unit in db2.mat `db`; rows per recording from the release scripts clipProcess_<recording>.m (loc)"},
    "db_chan_num": {"Description": "db.chan_num of the unit as released (the release's channel number; its mapping to the microwire labels of this run is not stated in the release)"},
    "db_loc_code": {"Description": "db.loc_code of the unit, as released"},
    "db_soz_code": {"Description": "db.SOZ_code of the unit, as released (seizure-onset-zone code used by the release scripts)"},
}, open(os.path.join(ROOT, "task-seizure_events.json"), "w"), indent=2)
print(json.dumps(summary, indent=1))
