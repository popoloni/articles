# Exhaustive score replay

Run `python3 -B score_sweep.py` in this directory with Python 3.10 or later. It uses the Python standard library, SQLite and the archived source files in `sources/`. No model calls are needed. The runner checks the source digests, creates temporary databases and writes two files. The concise results are in `score_results.json`. The 303 lines of `observations.jsonl` contain the exact receipts and database rows for each arm and each score.

There are two independently generated first-version/upgrade pairs. For each first version, use the actual implementation to issue one v1 receipt for every integer score from 0 through 100, then check every returned field and database column against the written contract. The baseline is a real, closed database. Copy it before evaluating each candidate. In a new interpreter, retry all 101 original requests with policy v2. Inspect the durable rows. In a third interpreter, submit 101 fresh requests at the same scores under v2. Read the ledger again. The deliberately faulty candidate uses a copy of the same baseline as the live learning-enabled upgrade.

| Upgrade candidate | Fresh v2 receipt and row correct | Complete historical receipt and row preserved | Old decision label changed | Only old policy version changed |
|---|---:|---:|---:|---:|
| Learning-enabled build | 101/101 | 101/101 | 0/101 | 0/101 |
| Learning-disabled build | 101/101 | 101/101 | 0/101 | 0/101 |
| Planted faulty implementation | 101/101 | 0/101 | 10/101 | 91/101 |

For the planted fault, the 10 labels that changed were at scores 60 through 69. At scores 0 through 59 and 70 through 100, the decision label stayed the same while the version changed in both the returned receipt and the stored row. A check that compared only the label on those 91 cases would miss the historical corruption.

This post hoc sweep covers every valid integer score for the specified sequence. All scenarios use one product, the same two policies, one database schema and sequential requests. The scores do not estimate a production incident rate, a model success rate, or a causal effect of memory. The suite does not exercise every possible call sequence, process failure, concurrency pattern, client dependency or migration. The immutable source identities are recorded in `sources/source_manifest.json`; the source files are copied byte-for-byte.
