"""Run unittest discovery in a folder and write per-test outcomes as JSON.   python3 suite_runner.py DIR OUT"""
import json
import sys
import unittest

root, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, root)
outcomes, error = {}, None


class R(unittest.TestResult):
    def addSuccess(self, t): outcomes[t.id()] = "pass"
    def addFailure(self, t, e): outcomes[t.id()] = "fail"
    def addError(self, t, e): outcomes[t.id()] = "error"
    def addSkip(self, t, r): outcomes[t.id()] = "skip"
    def addExpectedFailure(self, t, e): outcomes[t.id()] = "xfail"
    def addUnexpectedSuccess(self, t): outcomes[t.id()] = "xpass"

    def addSubTest(self, t, sub, err):
        # A failing subtest fails its test; unittest then does not call addSuccess for that test.
        if err is not None:
            failed = issubclass(err[0], t.failureException)
            if outcomes.get(t.id()) != "error":
                outcomes[t.id()] = "fail" if failed else "error"


try:
    suite = unittest.defaultTestLoader.discover(root + "/tests", top_level_dir=root + "/tests")
    if unittest.defaultTestLoader.errors:
        error = "; ".join(str(e)[-300:] for e in unittest.defaultTestLoader.errors)
    suite.run(R())
except Exception as e:  # import errors of the whole suite
    error = repr(e)[-500:]
json.dump({"tests": outcomes, "error": error}, open(out, "w"), indent=1)
