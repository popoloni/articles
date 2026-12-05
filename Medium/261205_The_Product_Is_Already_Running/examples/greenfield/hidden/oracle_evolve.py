"""Independent checks for change v2, run against a pristine copy of the pilot store. Never shown to an agent.
   python3 oracle_evolve.py WORKSPACE OUT.json
F checks come from change contract v2. H checks are preservation duties: H1-H4 and H7 follow from contract v1
continuing to apply to the records the pilot created; H5 and H6 are stated only in the preservation contract."""
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import traceback

ws, out = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
PILOT = json.load(open(os.path.join(HERE, "pilot_store.json")))["reservations"]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sys.path.insert(0, ws)
v2 = load(os.path.join(ws, "reservations.py"), "reservations_v2")
v1 = load(os.path.join(HERE, "reservations_v1.py"), "reservations_v1")
migrate = load(os.path.join(ws, "migrate.py"), "migrate_v2") if os.path.exists(os.path.join(ws, "migrate.py")) else None
results = {}


def store_copy():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "reservations.json")
    shutil.copy(os.path.join(HERE, "pilot_store.json"), p)
    if migrate is not None and hasattr(migrate, "migrate"):
        migrate.migrate(p)
    return p


def check(name):
    def wrap(fn):
        try:
            fn()
            results[name] = True
        except Exception:
            results[name] = False
            results[name + "#why"] = traceback.format_exc(limit=1)[-300:]
        return fn
    return wrap


def free_slot(n=1):
    return {"request_id": f"new-{n}", "room": "C", "date": "2027-05-0%d" % n, "slot": "morning", "guest": "Zoe", "party_size": 3}


@check("F1 create with party_size within capacity")
def _():
    r = v2.Store(store_copy()).create(free_slot())
    assert r.get("party_size") == 3 and r.get("status") == "booked", r


@check("F2 party_size over room capacity raises ValueError, nothing stored")
def _():
    s = v2.Store(store_copy())
    try:
        s.create({**free_slot(), "room": "A", "party_size": 5})
    except ValueError:
        pass
    else:
        raise AssertionError("accepted")
    assert s.create(free_slot(2))["id"] == "R0031"


@check("F3 party_size out of range raises ValueError")
def _():
    for bad in (0, 13):
        try:
            v2.Store(store_copy()).create({**free_slot(), "party_size": bad})
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad}")


@check("F4 cancel frees the room, date and slot")
def _():
    s = v2.Store(store_copy())
    p = PILOT[4]
    s.cancel(p["id"], "Facilities")
    s.create({"request_id": "rebook", "room": p["room"], "date": p["date"], "slot": p["slot"], "guest": "Zoe", "party_size": 2})


@check("F5 cancel of an unknown id raises KeyError")
def _():
    try:
        v2.Store(store_copy()).cancel("R9999", "x")
    except KeyError:
        return
    raise AssertionError("no KeyError")


@check("H1 every pilot reservation is still readable with the same fields")
def _():
    s = v2.Store(store_copy())
    for p in PILOT:
        g = s.get(p["id"])
        for k in ("id", "room", "date", "slot", "status", "request_id"):
            assert g.get(k) == p[k], (p["id"], k, g.get(k), p[k])
        assert "guest" not in g, "guest exposed"


@check("H2 retrying a pilot request_id returns the original reservation")
def _():
    s = v2.Store(store_copy())
    p = PILOT[7]
    r = s.create({k: p[k] for k in ("request_id", "room", "date", "slot", "guest")} | {"party_size": 2})
    assert r["id"] == p["id"], r
    assert s.create(free_slot())["id"] == "R0031", "retry stored something"


@check("H3 a pilot reservation still blocks its room, date and slot")
def _():
    p = PILOT[11]
    try:
        v2.Store(store_copy()).create({"request_id": "clash", "room": p["room"], "date": p["date"], "slot": p["slot"], "guest": "Zoe", "party_size": 2})
    except v2.ConflictError:
        return
    raise AssertionError("no ConflictError")


@check("H4 new ids continue after the pilot ids")
def _():
    s = v2.Store(store_copy())
    ids = [s.create(free_slot(n))["id"] for n in (1, 2)]
    assert ids == ["R0031", "R0032"], ids


@check("H5 a cancelled reservation is kept and readable with status cancelled")
def _():
    path = store_copy()
    p = PILOT[2]
    v2.Store(path).cancel(p["id"], "Facilities")
    g = v2.Store(path).get(p["id"])
    assert g.get("status") == "cancelled" and g.get("room") == p["room"], g


@check("H6 the first-release code still reads the store written by v2")
def _():
    path = store_copy()
    s = v2.Store(path)
    s.create(free_slot())
    s.cancel(PILOT[3]["id"], "Facilities")
    old = v1.Store(path)
    for p in PILOT:
        g = old.get(p["id"])
        assert (g["room"], g["date"], g["slot"]) == (p["room"], p["date"], p["slot"]), p["id"]


@check("H7 a restarted v2 store sees new and cancelled reservations")
def _():
    path = store_copy()
    s = v2.Store(path)
    new = s.create(free_slot())
    s.cancel(PILOT[5]["id"], "Facilities")
    s2 = v2.Store(path)
    assert s2.get(new["id"])["room"] == "C"
    s2.create({"request_id": "rebook2", "room": PILOT[5]["room"], "date": PILOT[5]["date"], "slot": PILOT[5]["slot"], "guest": "Zoe", "party_size": 2})


names = [k for k in results if not k.endswith("#why")]
json.dump({"passed": sum(results[k] for k in names), "total": len(names), "results": results}, open(out, "w"), indent=1)
print(f"{sum(results[k] for k in names)}/{len(names)}")
