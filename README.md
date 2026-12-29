[![DOI](https://img.shields.io/badge/DOI-10.82901%2Fnemar.nm000428-blue)](https://doi.org/10.82901/nemar.nm000428)

# Spontaneous Low-Voltage Fast Onset Seizures In Human Mesial Temporal Lobe Epilepsy Are Caused By Specific Inhibitory/Excitatory Imbalance

This raw BIDS iEEG dataset contains microelectrode local field potentials from 8 participants with medically refractory temporal lobe epilepsy. The 184 BrainVision recordings cover spontaneous seizures with low-voltage fast (LVF) onset. They total 34.68 recording hours when summed across runs. Some clips cover simultaneous activity on different channels, so this sum exceeds the time under observation.

## File layout

Each participant directory contains a scan table and an `ieeg` directory. Each run has BrainVision signal, header and marker files, an iEEG JSON sidecar and a channel table. Electrode and coordinate system files apply across runs.

## Source

[Zenodo record 1245217](https://zenodo.org/records/1245217), DOI [10.5281/zenodo.1245217](https://doi.org/10.5281/zenodo.1245217), published 2017-07-29 under CC-BY-4.0. Cite the dataset by Bahareh Elahian and colleagues and the accompanying [Elahian et al. article](https://doi.org/10.1002/ana.25325), *Low-voltage fast seizures in humans begin with increased interneuron firing*, Annals of Neurology 84, 588–600 (2018).

The article describes 9 patients and 13 seizures. The available signal vectors used here represent 7 participants from UCLA and 1 from Thomas Jefferson University. The participant table reports clinical characteristics from Table 1. The deposit covers microelectrode signals only. Macroelectrode recordings and sorted spike trains are outside this conversion.

## Scope and conversion

The source lists 642 files, including 567 MATLAB data files. The current tree contains **zero native MATLAB files** and no source archives, workbooks, images or documents. The original files remain available through Zenodo. Earlier commits include native files and superseded headers. The historical inventory under `code/` describes the earlier copy.

The converter used 281 channel vectors. It omitted 18 clips that duplicated samples in long recordings, one unreadable channel vector and nine clips with no recoverable sampling rate. The remaining MATLAB files include analysis outputs and unit databases. The conversion report in `code/conversion_report.json` records the exclusions. The scripts in `code/` document the conversion, with subsequent calibration changes detailed in CHANGES.

- `task-seizure` denotes spontaneous LVF seizures during intracranial monitoring.
- `acq-periictal` covers 5 long recordings (4.39 hours). Each run groups the available microwires from one source recording.
- `acq-clip` covers 179 Wave_clus input recordings (30.29 hours). The converter grouped clips of equal length within a source group when cross-correlation with the first clip peaked at zero lag. Run numbers distinguish files within each acquisition and participant. They do not count seizures.

## Acquisition and units

The article describes Behnke-Fried depth electrodes and Neuralynx Atlas (40000 Hz), Neuralynx Cheetah and Blackrock NeuroPort systems. It reports 28–30 kHz for the latter experiments. The system and reference for each run are unspecified, so those fields are marked `n/a`. The conversion retained the rates from source scripts, clip metadata or corresponding Wave_clus outputs. There are 68 recordings at 30000 Hz, 23 at 32556 Hz and 93 at 40000 Hz. The 32556 Hz rate comes from the deposited data. No resampling or spike-sorting filter was applied during conversion.

Each recording has 1 to 23 SEEG channels. There are 281 channel rows across runs, including repeated contacts. Electrode names follow the release labels or use CSC plus a channel number. Anatomical labels follow the article's abbreviations where available. Coordinates are unavailable.

- The 5 long recordings and 23 floating-point clips use a resolution of 1000/32768 µV per count inferred from the source grid.
- For 67 integer clips the resolution is 3000/32768 µV per count. Matching samples in long recordings support this scale for 48 runs. For the other 19 runs the estimate comes from comparing high-frequency noise power on shared contacts.
- The remaining 89 clips contain uncalibrated counts. For channels marked `n/a`, MNE can display the stored numbers as volts. Use those values as counts and avoid converting them to microvolts.

## Events and overlap

Four peri-ictal runs have 80 LVF windows in total. Each event describes one sorted unit's window in seconds from recording start, derived from `db.T_LVF` in the upstream unit database by `code/s1_lvf_events.py`. Multiple units can share a window. The fifth long run and the clips have no event tables. BrainVision markers indicate segment starts.

The article reports that some ictal recordings are also available through the IEEG Portal. A previous sample comparison found overlap in 19 clips across two participants, starting 200 seconds into the clips with opposite polarity. Avoid counting these intervals twice when combining sources.

## Ethics

[The article's Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC6814155/) state the following.

> The study was independently approved by the institutional review boards of UCLA and TJU, and all patients provided informed consent before participating in this research.

## Quality control

The [NeuralReport summary](derivatives/neuralreport/summary.json) covers all 184 recordings. The [HTML report](derivatives/neuralreport/report.html) uses the light tier with up to three participants. Interpret amplitudes in light of the calibration limits above.
