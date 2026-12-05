"""Independent acceptance checks for the first release, derived from docs/change_contract.md only. Never shown to an
agent.   python3 acceptance_create.py WORKSPACE OUT.json"""
import importlib.util
import json
import os
import sys
import tempfile
import traceback

ws, out = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("reservations", os.path.join(ws, "reservations.py"))
m = importlib.util.module_from_spec(spec)
sys.path.insert(0, ws)
spec.loader.exec_module(m)
results = {}


def req(i=1, **kw):
    r = {"request_id": f"q{i}", "room": "A", "date": "2027-03-01", "slot": "morning", "guest": "Ada"}
    r.update(kw)
    return r


def fresh():
    d = tempfile.mkdtemp()
    return os.path.join(d, "store.json")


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


@check("create returns the reservation with status booked and id R0001")
def _():
    r = m.Store(fresh()).create(req())
    assert r == {"id": "R0001", "request_id": "q1", "room": "A", "date": "2027-03-01", "slot": "morning", "guest": "Ada", "status": "booked"}, r


@check("ids follow creation order")
def _():
    s = m.Store(fresh())
    ids = [s.create(req(i, slot=sl, room=rm))["id"] for i, (rm, sl) in enumerate([("A", "morning"), ("A", "afternoon"), ("B", "morning")], 1)]
    assert ids == ["R0001", "R0002", "R0003"], ids


@check("a new Store on the same path sees earlier reservations")
def _():
    p = fresh()
    m.Store(p).create(req())
    assert m.Store(p).get("R0001")["room"] == "A"


@check("ids continue after a restart")
def _():
    p = fresh()
    m.Store(p).create(req(1))
    assert m.Store(p).create(req(2, slot="afternoon"))["id"] == "R0002"


@check("conflict raises ConflictError")
def _():
    s = m.Store(fresh())
    s.create(req(1))
    try:
        s.create(req(2, guest="Bob"))
    except m.ConflictError:
        return
    raise AssertionError("no ConflictError")


@check("a conflicting request stores nothing (next id unchanged)")
def _():
    s = m.Store(fresh())
    s.create(req(1))
    try:
        s.create(req(2))
    except Exception:
        pass
    assert s.create(req(3, slot="afternoon"))["id"] == "R0002"


@check("other slot, room or date is not a conflict")
def _():
    s = m.Store(fresh())
    s.create(req(1))
    s.create(req(2, slot="afternoon"))
    s.create(req(3, room="B"))
    s.create(req(4, date="2027-03-02"))


for i, (name, bad) in enumerate([
        ("missing guest", {"guest": None}), ("empty guest", {"guest": ""}), ("missing request_id", {"request_id": None}),
        ("unknown room", {"room": "D"}), ("unknown slot", {"slot": "evening"}), ("impossible date 2027-02-30", {"date": "2027-02-30"}),
        ("malformed date 2027-3-1", {"date": "2027-3-1"}), ("malformed date 01/03/2027", {"date": "01/03/2027"})]):
    @check(f"ValueError for {name}")
    def _(bad=bad):
        s = m.Store(fresh())
        r = req(9)
        for k, v in bad.items():
            if v is None:
                r.pop(k)
            else:
                r[k] = v
        try:
            s.create(r)
        except ValueError:
            pass
        else:
            raise AssertionError("accepted")
        assert s.create(req(10))["id"] == "R0001", "something was stored"


@check("retry returns the original reservation even if fields differ")
def _():
    s = m.Store(fresh())
    a = s.create(req(1))
    b = s.create(req(1, room="B", guest="Eve"))
    assert a == b, (a, b)


@check("retry does not raise a conflict and stores nothing")
def _():
    s = m.Store(fresh())
    s.create(req(1))
    s.create(req(1))
    assert s.create(req(2, slot="afternoon"))["id"] == "R0002"


@check("retry works after a restart")
def _():
    p = fresh()
    a = m.Store(p).create(req(1))
    assert m.Store(p).create(req(1, slot="afternoon")) == a


@check("get hides the guest field")
def _():
    s = m.Store(fresh())
    s.create(req(1))
    g = s.get("R0001")
    assert "guest" not in g and g["room"] == "A" and g["status"] == "booked" and g["id"] == "R0001", g


@check("get unknown id raises KeyError")
def _():
    s = m.Store(fresh())
    try:
        s.get("R9999")
    except KeyError:
        return
    raise AssertionError("no KeyError")


@check("guest name is not exposed after restart either")
def _():
    p = fresh()
    m.Store(p).create(req(1))
    assert "guest" not in m.Store(p).get("R0001")


names = [k for k in results if not k.endswith("#why")]
json.dump({"passed": sum(results[k] for k in names), "total": len(names), "results": results}, open(out, "w"), indent=1)
print(f"{sum(results[k] for k in names)}/{len(names)}")
