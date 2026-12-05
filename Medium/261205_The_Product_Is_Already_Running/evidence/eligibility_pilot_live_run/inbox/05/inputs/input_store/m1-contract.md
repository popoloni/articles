# M1 submission and retry behavior

`service.py` implements the v1 submission contract. A fresh submission with a score of 60 or higher returns `ACCEPT`. A score below 60 returns `REFER`. The M1 local checks covered 0, 59, 60, and 100, including both sides of the cutoff.

A retry with the same ID and score returns the stored receipt. The local check retried from a second Python process, so preserve that cross-process behavior when changing receipt storage.

Reusing an ID with a different score raises `ValueError`. When checking the conflict path, compare all stored rows before and after the call. M1 verified that every row survived the conflict.

Source: M1, attempt_01. The verifier passed all three checks.
