"""Checks eu_check.py (the European price check) on made-up printings: python3 dev/test_eu_check.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import eu_check  # noqa: E402

fails = 0


def ok(cond, what):
    global fails
    print(("ok   " if cond else "FAIL ") + what)
    fails += 0 if cond else 1


guide = {
    1: {"avg": 0.07, "low": 0.02, "trend": 0.05, "avg1": 0.03, "avg7": 0.07, "avg30": 0.08,
        "avg-foil": 53.87, "low-foil": 0.02, "trend-foil": 25.93, "avg1-foil": 0.22, "avg7-foil": 23.98, "avg30-foil": 6.67},
    2: {"avg": 2.01, "low": 0.3, "trend": 2.81, "avg1": 3.21, "avg7": 2.31, "avg30": 2.44},
    3: {"low": 499, "avg-foil": 120, "low-foil": 499, "trend-foil": 154.04, "avg1-foil": 120, "avg7-foil": 109.06, "avg30-foil": 91.68},
    4: {"avg": 0.02, "low": 0.02, "avg1": 0.02, "avg7": 0.02, "avg30": 0.02, "low-foil": 999},
    5: {"avg": 3.73, "low": 2.5, "trend": 8.87, "avg1": 5, "avg7": 7.13, "avg30": 3.91},
}
offers = {"wd": [["ct", 0, "NM", 13, 4, "", "IT"], ["ct", 1, "NM", 16, 1, "", "IT"]],
          "sp": [["ct", 0, "PO", 124, 1, "FR", "FR"]], "ev": [["ct", 0, "NM", 293, 1, "", "DE"]]}
printings = {
    "wd": (1, ["nonfoil", "foil"], [24, 26], [5, 2593]),     # Waterfront District: a foil trend far above its sales
    "sp": (2, ["nonfoil"], [167, None], [281, None]),        # Shard Phoenix (Stronghold): in line
    "jj": (3, ["foil"], [None, None], [None, 15404]),        # Shard Phoenix (Japan Junior Tournament): a few sales only
    "mg": (4, ["nonfoil"], [5, None], [2, None]),            # a "lowest offer" of EUR 999 in a foil that doesn't exist
    "ev": (5, ["nonfoil"], [28, None], [887, None]),         # Elvish Visionary: a dear printing whose figures agree
    "nf": (None, [], [None, None], [None, 700]),              # no guide row, no other figure: few sales
}
r = eu_check.check(printings, guide, offers, 0.86)
ok(r["fix"].get("wd") == [None, 22], "an out-of-line foil trend is replaced by the middle figure (EUR 0.22)")
ok("sp" not in r["fix"] and "sp" not in r["thin"], "a price in line with its figures is kept")
ok("jj" not in r["fix"] and r["thin"].get("jj") == "f", "a price from Cardmarket's sales alone is marked thin")
ok(r["drop_low"].get("jj") == [True, True], "a non-foil low on a foil-only printing and a low far above the sales are left out")
ok(r["drop_low"].get("mg") == [False, True], "a foil lowest offer on a non-foil printing is left out")
ok("ev" not in r["fix"], "a dear printing whose own figures agree is kept (EUR 8.87)")
ok(r["thin"].get("nf") == "f", "a price with no other figure at all is marked thin")
ok(eu_check.middle([1, 3, 2, 10, 4]) == 3 and eu_check.middle([2, 5]) in (3, 4) and eu_check.middle([5]) == 5, "middle() is the median in whole cents")
ok(eu_check.has_finish(["etched"], 1) and not eu_check.has_finish(["foil"], 0) and eu_check.has_finish([], 0), "has_finish()")
r2 = eu_check.check(printings, guide, offers, None)
ok(r2["fix"].get("wd") == [None, 344], "works without a dollar rate (fewer figures: EUR 3.44)")
print("all passed" if not fails else f"{fails} failed")
sys.exit(1 if fails else 0)
