"""d3-zen-lvf-seizures text files (dataset_description, participants, electrodes, README). Usage: python b3w10_finalize_lvf.py <src> <bids>"""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w10_common import wtsv, wjson

SRC, OUT = sys.argv[1], sys.argv[2]
rep = json.load(open(os.path.join(OUT, "code", "conversion_report.json")))
R = rep["recordings"]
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
subs = sorted({r["stem"].split("_")[0] for r in R})
rows = []
for s in subs:
    k = s[4:]
    t = T1.get(k)
    rows.append([s, *(t if t else ("n/a",) * 7)])
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "site", "age", "sex", "ieeg_soz", "surgery", "pathology", "outcome"], rows)
wjson(os.path.join(OUT, "participants.json"), {
    "participant_id": {"Description": "BIDS subject label"},
    "site": {"Description": "Recording centre (article): UCLA = University of California, Los Angeles; TJU = Thomas Jefferson University"},
    "age": {"Description": "Age in years, from Table 1 of the article", "Units": "year"},
    "sex": {"Description": "Gender as given in Table 1 of the article", "Levels": {"M": "male", "F": "female"}},
    "ieeg_soz": {"Description": "Seizure onset zone on intracranial EEG (Table 1 of the article)"},
    "surgery": {"Description": "Surgery (Table 1): ATL = anterior temporal lobectomy; RNS = responsive neurostimulator"},
    "pathology": {"Description": "Pathology (Table 1); FCD = focal cortical dysplasia"},
    "outcome": {"Description": "Postoperative outcome (Table 1)"}})
# Use the reviewed dataset metadata shipped with the conversion code.
release = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for fn in ("dataset_description.json", "README.md", "CHANGES", ".bidsignore"):
    if os.path.abspath(OUT) != release:
        import shutil
        shutil.copyfile(os.path.join(release, fn), os.path.join(OUT, fn))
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
