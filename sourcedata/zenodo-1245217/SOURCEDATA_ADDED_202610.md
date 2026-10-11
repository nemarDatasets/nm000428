# Original release files added to sourcedata/ (2026-10)

Added to `sourcedata/zenodo-1245217/` in the sourcedata completion pass of 2026-10: 302 files, 41.02 GB.

- The 302 converted signal .mat files of the Zenodo record that the first upload did not duplicate (their signals are in the BIDS runs).

Changes for privacy:

- MAT header 'Created on' day set to 01 in 281 files (fixed-length edit of the 116-byte header text; data bytes unchanged). All other bytes as downloaded.

Before upload every added file passed the campaign privacy gate (file names, text, MAT headers and strings, zip member names and text members: no day-of-month other than 01, no names or identifiers).
