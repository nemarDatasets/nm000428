"""d3-zen-lvf-seizures text files (dataset_description, participants, electrodes, README). Usage: python b3w10_finalize_lvf.py <src> <bids>"""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w10_common import wtsv, wjson

SRC, OUT = sys.argv[1], sys.argv[2]
rec = json.load(open(os.path.join(SRC, "_repository_metadata", "record.json")))
rep = json.load(open(os.path.join(OUT, "code", "conversion_report.json")))
R = rep["recordings"]
AUTH = [c["name"] for c in rec["metadata"]["creators"]]
ANAT = {"LA": "left amygdala", "LAH": "left anterior hippocampus", "LEC": "left entorhinal cortex", "LMH": "left middle hippocampus",
        "LPH": "left posterior hippocampus", "RA": "right amygdala", "RAH": "right anterior hippocampus", "REC": "right entorhinal cortex",
        "RMH": "right middle hippocampus", "RPH": "right posterior hippocampus", "LPHG": "left parahippocampal gyrus"}
# Table 1 of Elahian et al. 2018 (Ann Neurol 84:588-600; PMC6814155)
T1 = {"TJ041": ("TJU", 20, "M", "Right mesial neocortical temporal", "Right ATL", "Gliosis", "Engel III at 6 yr"),
      "TJ049": ("TJU", 39, "F", "Left mesial temporal", "Left ATL", "Gliosis", "Engel Ia at 5 yr"),
      "428": ("UCLA", 44, "M", "Left mesial temporal", "Left ATL", "Gliosis", "Engel Ib at 4 yr"),
      "439": ("UCLA", 48, "F", "Right mesial temporal", "Right ATL", "FCD 1c", "Engel Ia at 4 yr"),
      "461": ("UCLA", 21, "M", "Left mesial temporal", "Left ATL", "Cortical and hippocampal tubers", "Lost to follow-up"),
      "462": ("UCLA", 27, "M", "Left mesial neocortical temporal", "Left temporal, hippocampal sparing", "Gliosis", "Engel III at 1 yr"),
      "487": ("UCLA", 33, "F", "Left mesial temporal", "RNS", "n/a", "n/a"),
      "488": ("UCLA", 38, "M", "Right mesial temporal frontal", "Right ATL", "Hippocampal sclerosis", "Engel I at 3 mo"),
      "489": ("UCLA", 46, "F", "Left and right mesial temporal", "RNS", "n/a", "n/a")}
subs = sorted({r["sub"] for r in R})
rows = []
for s in subs:
    k = s[4:]
    t = T1.get(k)
    rows.append([s, k, *(t if t else ("n/a",) * 7)])
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "source_id", "site", "age", "sex", "ieeg_soz", "surgery", "pathology", "outcome"], rows)
wjson(os.path.join(OUT, "participants.json"), {
    "source_id": {"Description": "Patient identifier used in the release file names and in the article (UCLA patient number, or TJU patient TJ049)"},
    "site": {"Description": "Recording centre (article): UCLA = University of California, Los Angeles; TJU = Thomas Jefferson University"},
    "age": {"Description": "Age in years, from Table 1 of the article", "Units": "year"},
    "sex": {"Description": "Gender as given in Table 1 of the article", "Levels": {"M": "male", "F": "female"}},
    "ieeg_soz": {"Description": "Seizure onset zone on intracranial EEG (Table 1 of the article)"},
    "surgery": {"Description": "Surgery (Table 1): ATL = anterior temporal lobectomy; RNS = responsive neurostimulator"},
    "pathology": {"Description": "Pathology (Table 1); FCD = focal cortical dysplasia"},
    "outcome": {"Description": "Postoperative outcome (Table 1)"}})
wjson(os.path.join(OUT, "dataset_description.json"), {
    "Name": "Microelectrode LFP during spontaneous low-voltage fast onset seizures in mesial temporal lobe epilepsy (Elahian et al., 2018)",
    "BIDSVersion": "1.10.0", "DatasetType": "raw", "License": "CC-BY-4.0", "Authors": AUTH,
    "Funding": ["NIH R01 NS033310 (J. Engel)", "Commonwealth Universal Research Enhancement program grant 4100077067",
                "NIH K23 NS094633 (5K23NS094633-02, S.A. Weiss)", "NIH R01 NS084017 (5R01NS084017-05, I. Fried)", "NIH NS033221 (I. Fried)"],
    "EthicsApprovals": ["Institutional review boards of UCLA and Thomas Jefferson University; all patients gave informed consent (article)"],
    "HowToAcknowledge": "Cite Elahian B, Lado NE, Mankin E, et al. Low-voltage fast seizures in humans begin with increased interneuron firing. Ann Neurol 2018;84:588-600, doi:10.1002/ana.25325; and the Zenodo dataset doi:10.5281/zenodo.1245217.",
    "ReferencesAndLinks": ["https://doi.org/10.1002/ana.25325", "https://doi.org/10.5281/zenodo.1245217", "https://github.com/shennanw/lvf_code"],
    "Keywords": ["epilepsy", "low-voltage fast seizure onset", "mesial temporal lobe epilepsy", "microelectrode", "local field potential", "single units", "interneurons", "Behnke-Fried"],
    "SourceDatasets": [{"DOI": "doi:10.5281/zenodo.1245217", "URL": "https://zenodo.org/records/1245217",
                        "Version": f"Zenodo record {rec['id']} (published {rec['metadata'].get('publication_date')})"}],
    "GeneratedBy": [{"Name": "b3w10_convert_lvf.py", "Description": "Lossless repackaging of the per-channel MATLAB vectors into BrainVision (integer counts with the stated resolution). Code in code/."}]})
# electrodes: one row per channel name per subject; no coordinates released
for sd in sorted(glob.glob(os.path.join(OUT, "sub-*", "ieeg"))):
    sub = sd.split(os.sep)[-2]
    names = []
    for ch in sorted(glob.glob(os.path.join(sd, "*_channels.tsv"))):
        with open(ch) as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r["name"] not in names:
                    names.append(r["name"])
    def lab(n):
        p = re.sub(r"\d+$", "", n)
        return ANAT.get(p, "n/a")
    wtsv(os.path.join(sd, f"{sub}_space-Other_electrodes.tsv"), ["name", "x", "y", "z", "size", "group", "anatomical_label"],
         [[n, "n/a", "n/a", "n/a", "n/a", re.sub(r"\d+$", "", n) if not n.startswith("CSC") else "n/a", lab(n)] for n in names])
    wjson(os.path.join(sd, f"{sub}_space-Other_coordsystem.json"), {"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "n/a",
          "iEEGCoordinateSystemDescription": "No electrode coordinates are released. x, y, z = n/a; anatomical_label from the electrode-name abbreviations defined in the article figure legends (n/a where the article does not define the abbreviation or the channel is only numbered)."})
wjson(os.path.join(OUT, "space-Other_electrodes.json"), {"anatomical_label": {"Description": "Region of the depth electrode carrying the microwire, from the abbreviations defined in the figure legends of Elahian et al. 2018 (LA = left amygdala, LAH = left anterior hippocampus, LEC = left entorhinal cortex, LMH = left middle hippocampus, LPH = left posterior hippocampus, RA = right amygdala, RAH = right anterior hippocampus, REC = right entorhinal cortex, RMH = right middle hippocampus, RPH = right posterior hippocampus, LPHG = left parahippocampal gyrus). n/a = not defined in the article."},
                                                         "group": {"Description": "Depth electrode (channel-name prefix); n/a for numbered channels (CSC<n>)"}})
per = [r for r in R if r["kind"] == "periictal"]; clp = [r for r in R if r["kind"] == "clip"]
hp = sum(r["duration_s"] for r in per) / 3600; hc = sum(r["duration_s"] for r in clp) / 3600
def lst(rs):
    return "\n".join(f"  - `{r['stem']}`: {r.get('source_recording') or r.get('group')} ({r.get('seizure_label', 'long recording')}), {r['n_channels']} ch, {r['sfreq']:.0f} Hz, {r['duration_s']/60:.1f} min" for r in rs)
sk = rep.get("skipped_clips", []); nc = rep.get("not_converted", []); sp = rep.get("sourcedata_policy", {})
open(os.path.join(OUT, "README"), "w").write(f"""# Microelectrode LFP during spontaneous low-voltage fast (LVF) onset seizures in human mesial temporal lobe epilepsy

Local field potentials recorded from microelectrodes (Behnke-Fried combined macro-/micro-depth electrodes) in patients
with medically refractory temporal lobe epilepsy during spontaneous seizures with low-voltage fast (LVF) onset, at the
University of California, Los Angeles (UCLA) and Thomas Jefferson University (TJU). Data of Elahian et al. (2018),
"Low-voltage fast seizures in humans begin with increased interneuron firing", Ann Neurol 84:588-600
(doi:10.1002/ana.25325), released on Zenodo as "Spontaneous Low-Voltage Fast Onset Seizures in Human Mesial Temporal
Lobe Epilepsy Are Caused by Specific Inhibitory/Excitatory Imbalance" (doi:10.5281/zenodo.1245217, CC-BY-4.0).

Article (methods): 200 microelectrodes in 9 patients (7 UCLA, 2 TJU), 13 spontaneous seizures. Wide-bandwidth
(0.001-8 kHz) iEEG and LFPs from macro- and microelectrode contacts, 40k samples/s, gain x10,000, Atlas system
(Neuralynx). In some experiments wide-bandwidth (0.001-6 kHz) LFPs were recorded with a Cheetah (Neuralynx) or a
NeuroPort (Blackrock; 28-30 kS/s) system. Units were sorted with Wave_clus after 300-3000 Hz filtering. Data
availability statement: "Some of the raw ictal local field potential recordings are available on the international
EEG portal (www.ieeg.org). Some raw and all analyzed data are available on a permanent Zenodo repository." This BIDS
dataset holds the raw microelectrode signals of the Zenodo release; the macroelectrode iEEG is not in the release.

## Recordings ({len(R)} recordings, {len(subs)} subjects)
- `acq-periictal`: the long peri-ictal recordings of patients 487, 488 and 489 (article: "45- to 60-minute peri-ictal
  LFP recordings from the SOZ that were available for a subset of the patients (487, 488, 489)"), one recording per
  release prefix `<patient>_<recording>` (the article calls the seizures e.g. 487_44), all microwire channels of that
  recording; {hp:.2f} h in total. Sampling rate 40 kHz (article; Fs = 40000 in the release scripts
  clipProcess_487_038/487_044/488_010/489_000.m). The release values lie on a 1000/32768 uV grid and saturate at
  +-2999.9 uV, as Neuralynx exports in microvolts with a +-3000 uV input range do; they are stored here as INT_32 counts
  with resolution 1000/32768 uV, which reproduces every released value exactly. Unit (uV) inferred from that grid and range;
  the release does not state it.
{lst(per)}
- `acq-clip`: the Wave_clus input clips of the release (`<patient>[_2]wave_in_<label>.mat`, `WC_in*.mat`) that are not
  an exact copy of a stretch of a long recording; {hc:.2f} h in total. Clips of one release group with the same length that
  start together (lag 0 of the cross-correlation with the group's first clip) form one recording; other clips are
  separate recordings. Integer clips are stored unchanged as A/D counts (units n/a: the scale is not stated; for patients
  487/489 the clips that do overlap a long recording equal counts x 3000/32768 uV). Sampling rate: `sr` in the clip file
  (UCLA wave_in, 40 kHz) or `par.sr` of the Wave_clus output of the same release group (WC_out*: 428, 439, 461 and
  462 seizure 2: 30 kHz; 462 seizure 1: 40 kHz; TJU-492: 32556 Hz). The seizure label (`segment` column of scans.tsv)
  is taken from the file names: `462_2` = second seizure of 462, `TJU-492` = TJ049 seizure 2 (the release scripts load
  "TJ049sz2" clips; interpretation of the file names), `a428`/`b428` = clip sets a and b of 428.
{lst(clp)}
- Release clips identical (sample by sample, x 3000/32768) to a stretch of a long recording are not written again
  ({len(sk)} files; listed in code/conversion_report.json, with the start sample in the long recording).
- Not converted ({len(nc)} files; each is kept unchanged in `sourcedata/zenodo-1245217/`): {'; '.join(f"{x['file']} ({x['reason']})" for x in nc) or 'none'}.
  The `TJU-49` clips (5 files) and the `newTJU-492` clips (4 files) have no sampling rate in the release (no `sr`, and no
  readable Wave_clus output with `par.sr` for these groups), so no rate is assumed for them. The 489_000 peri-ictal
  recording is written without LEC2 because `489_000_LEC2.mat` cannot be read (its 489_2wave_in_LEC2 clip is written).

## Channels and localisation
Channel names are the release labels: depth-electrode name + microwire number (e.g. LA3). Numbered channels of the
older UCLA and TJU clips are called `CSC<n>` after the channel number in the file name (their electrode/region is not
given in the release). No coordinates are released. `electrodes.tsv` has x, y, z = n/a and an `anatomical_label`
taken from the abbreviations the article defines in its figure legends (LA = left amygdala, LAH = left anterior
hippocampus, LEC = left entorhinal cortex, LMH = left middle hippocampus, LPH = left posterior hippocampus, RA = right
amygdala, RAH = right anterior hippocampus, REC = right entorhinal cortex, RMH = right middle hippocampus, RPH = right
posterior hippocampus, LPHG = left parahippocampal gyrus). Labels the article does not define (LPGH, LTP, LSTG) are n/a.
Seizure onset zone per patient: participants.tsv (Table 1). The release's soz_*/nsoz_* CSV files and the unit databases
are per sorted unit, not per channel.

## Participants
Age, gender, iEEG seizure onset zone, surgery, pathology and outcome are copied from Table 1 of the article.

## Sourcedata (`sourcedata/zenodo-1245217/`)
Every release file except: (a) the signal .mat files converted losslessly above, (b) the clips identical to a long
recording, and (c) the two unit databases `db2.mat` (5.3 GB) and `DBfinal.mat` (4.7 GB). (c) are processed per-unit
databases (spike rasters at 10 kHz, LVF times, SOZ codes, ripple detections, Gaussian-smoothed rates); they stay on
Zenodo (doi:10.5281/zenodo.1245217). Kept: the analysis code (.m, `Read me.rtf` renamed `Read_me.rtf`), the Wave_clus
outputs (`*wave_out*`, `WC_out*`, `WC-out*`: spike times, waveforms and clustering parameters), phase-analysis results
(`*_PA*.mat`), spectrogram files (`stft*`), unit statistics (soz/nsoz CSV, xlsx) and a figure. These are processed
analysis outputs of the release, kept unchanged; they are not raw signals.

## Privacy
The release holds patient numbers, channel labels and signals. MAT-file headers carry 2017-2018 export timestamps
(analysis dates, not recording dates); a few release scripts mention clip clock times (e.g. `TJ049_sz2_14:14:4`) of the
seizure, without dates. No names, birth dates, recording dates or hospital record numbers were found (string scan of
every .mat in sourcedata: {len(rep.get('privacy_flags', []))} flagged strings, all MAT export headers). The only e-mail
addresses are in code comments: the first author's address in one analysis script and the authors of two bundled
third-party MATLAB functions (brewermap.m, swtest.m); they are left as released.
""")
open(os.path.join(OUT, "CHANGES"), "w").write("1.0.0 2026-10-08\n  - BIDS conversion of Zenodo doi:10.5281/zenodo.1245217 for NEMAR.\n")
open(os.path.join(OUT, ".bidsignore"), "w").write("code/\nscans.json\n")
print("FINALIZED")
