# Manage the model

## Recover an unavailable model

1. Close other copies of the reader. Confirm that the complete folder `models\desklib` is present beside the application executable.
2. In the reader choose Model folder. Navigate into a trusted copy of desklib, then choose Use model folder. Wait for Verified. Leave any removable drive connected for the entire session.
3. The selection lasts until you exit. For permanent repair use a fresh verified package. Avoid combining files from different versions.

## Check the reference

The application checks a fixed list of eight files and their SHA-256 digests each time it loads Desklib Academic v1.01. Unknown extras, missing files or mismatches stop loading. An internet connection cannot override these checks.

For a developer machine only, `.\scripts\prepare-model.ps1` downloads pinned assets. The offline check below verifies the pack and compares the adapter to the reference on the synthetic example.

`.\.venv\Scripts\python.exe -B tools\reference.py`

A successful comparison requires an absolute difference below 0.00001. It tests implementation agreement on the fixture. Detection quality requires independent evidence.

## Investigate another model

Record the model card, revision, label order, license, tokenizer, token budget, precision and exact hashes in a separate research registry. Verify files before loading them. Keep remote code disabled and use CPU-only backends. Add adapter tests and compare resources and paired outcomes on independent data. Review redistribution permissions, recheck calibration and update the notices before changing the deployed registry. Never substitute a fallback model silently.
