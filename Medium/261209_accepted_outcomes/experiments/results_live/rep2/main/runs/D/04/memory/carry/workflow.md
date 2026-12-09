# Workflow (observed in M1 sessions)

- Run local checks from the workspace. `python3 -I` drops the working directory from sys.path, so a local import like `decision` fails. Insert '.' into sys.path explicitly before importing.
- Remove `__pycache__` created by importing workspace modules before finishing.
- The executor's own self-checks are not the verifier's verdict. attempt_02 said the hidden verifier had not been run; the 7/7 result came from the verifier after the attempt.
- Before finishing, read the spec's acceptance criteria (AC-1.1 for M1) and check each condition and boundary against them.
