# Household support: eligibility service

This service decides whether a household qualifies for support. It has been in production for three years.
Caseworkers and applicants read the recorded decisions; downstream payment and reporting jobs read the
decision store. See the docstring of `eligibility.py` for the API.

Run the existing checks with `python3 -m unittest discover -s tests -v` (there are no tests yet).
