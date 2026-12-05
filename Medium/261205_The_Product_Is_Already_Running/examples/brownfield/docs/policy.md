# Eligibility policy, version 3 (approved by the Benefits policy team)

1. A request needs request_id, applicant_id, age, household_size and income (yearly, euros). A request with any
   of them missing or empty is **incomplete**: it is not decided, and the decision lists the missing fields in
   that order.
2. The applicant must be at least 18 years old; otherwise the request is ineligible with reason `AGE`.
3. Household income **at or below** the threshold is eligible: 20,000 for one person, 27,000 for two, plus 6,000
   for each further person. Income above the threshold is ineligible with reason `INCOME`.
4. When both apply, the reasons are listed in the order `AGE`, `INCOME`.
5. A retried request (same request_id) returns the decision already recorded, unchanged, and records nothing new.
6. Every new decision is appended to the audit history.
7. A decision may be read by a caseworker or by the applicant it concerns; anyone else is refused.
