"""Eligibility decisions for the household support service.

Public API
    Store()                                   in-memory decision store (decisions by request id, audit history)
    decide(request, store) -> dict            decide one request and record the decision
    read_decision(request_id, store, reader)  return a recorded decision to an allowed reader

A request is a dict with request_id, applicant_id, age, household_size and income (yearly, euros).
A decision is a dict with request_id, applicant_id, status ("eligible", "ineligible" or "incomplete"),
reasons (list of reason codes) and missing (list of missing fields).
"""

THRESHOLDS = {1: 20000, 2: 27000}
EXTRA_PER_PERSON = 6000
REQUIRED = ("request_id", "applicant_id", "age", "household_size", "income")


class Store:
    def __init__(self):
        self.decisions = {}
        self.history = []


def income_threshold(household_size):
    if household_size <= 2:
        return THRESHOLDS[household_size]
    return THRESHOLDS[2] + EXTRA_PER_PERSON * (household_size - 2)


def _missing(request):
    return [f for f in REQUIRED if request.get(f) in (None, "") and f != "income"]


def decide(request, store):
    rid = request.get("request_id")
    if rid in store.decisions:
        return dict(store.decisions[rid])
    missing = _missing(request)
    decision = {"request_id": rid, "applicant_id": request.get("applicant_id"), "reasons": [], "missing": missing}
    if missing:
        decision["status"] = "incomplete"
    else:
        income = int(request.get("income") or 0)
        if request["age"] < 18:
            decision["reasons"].append("AGE")
        if not income < income_threshold(request["household_size"]):
            decision["reasons"].append("INCOME")
        decision["status"] = "ineligible" if decision["reasons"] else "eligible"
    if rid is not None:
        store.decisions[rid] = dict(decision)
        store.history.append({"seq": len(store.history) + 1, "request_id": rid, "status": decision["status"]})
    return decision


def read_decision(request_id, store, reader):
    decision = store.decisions[request_id]
    if reader.get("role") == "caseworker" or reader.get("id") == decision["applicant_id"]:
        return dict(decision)
    raise PermissionError("reader may not see this decision")
