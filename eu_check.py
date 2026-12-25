"""Checks the European (Cardmarket) prices before they are published.

Scryfall's `eur` is Cardmarket's trend price, worked out from a printing's recent
sales, so a few odd sales can lift it far above what copies of the printing sell
for (a Waterfront District foil at EUR 25.93 while copies are offered at EUR 0.02).
Cardmarket's own lowest offer can be just as far off: a joke listing at EUR 999,
or an offer in a finish the printing was never made in. This module compares
each price with the other figures known for the same printing and finish:

- Cardmarket's price guide: the average selling price of the offers (`avg`), the
  lowest offer (`low`), and the average sale price of the last 1, 7 and 30 days;
- the cheapest CardTrader offer from a seller in Europe;
- the US market price (TCGplayer, via Scryfall), converted to euros.

A trend price more than RATIO times the middle of those figures (and at least
MIN_GAP cents above it, with at least MIN_FIGURES figures) is replaced by that
middle figure; a lowest offer out of line the same way is left out, so the site
shows the trend instead. A trend price that rests on Cardmarket's sales alone (no
offer at or below it, no CardTrader offer and no US price) is marked "thin": the
site shows it as a rough figure from few sales. Prices are in cents throughout.
"""

RATIO = 3            # a price this many times the middle of the other figures is out of line ...
MIN_GAP = 100        # ... when it is also at least EUR 1 above it
MIN_FIGURES = 3      # figures needed before a trend price is replaced
MIN_FIGURES_LOW = 2  # figures needed before a lowest offer is left out
GUIDE_KEYS = ("avg", "low", "avg1", "avg7", "avg30")


def cents(value):
    try:
        v = int(round(float(value) * 100)) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None
    return v if v and v > 0 else None


def middle(values):
    """The median of the values, in whole cents."""
    v = sorted(values)
    n = len(v)
    return v[n // 2] if n % 2 else int(round((v[n // 2 - 1] + v[n // 2]) / 2))


def has_finish(finishes, slot):
    """Whether a printing was made in a finish: slot 0 non-foil, 1 foil (etched counts as foil)."""
    if not finishes:
        return True
    return "nonfoil" in finishes if slot == 0 else bool({"foil", "etched"} & set(finishes))


def out_of_line(value, others, need):
    """The middle of `others` when `value` is out of line with them, else None."""
    if value is None or len(others) < need:
        return None
    m = middle(others)
    return m if value > RATIO * m and value - m >= MIN_GAP else None


def check(printings, guide, offers, usd_to_eur):
    """printings: {Scryfall id: (Cardmarket product, finishes, [usd, usd foil], [eur, eur foil])}
    (prices in cents or None); guide: {Cardmarket product: price guide row (euros)};
    offers: {Scryfall id: offer rows} (CardTrader's are ["ct", foil, condition, cents, ...]);
    usd_to_eur: the ECB's rate, or None. Returns
    {"fix": {id: [eur or None, eur foil or None]}, "thin": {id: "n" | "f" | "nf"},
     "drop_low": {id: [bool, bool]}, "examples": [...]} where `fix` holds only the replaced prices."""
    fix, thin, drop_low, examples = {}, {}, {}, []
    for sid, (product, finishes, usd, eur) in printings.items():
        row = guide.get(product) or {}
        ct = [[], []]
        for o in (offers or {}).get(sid) or []:
            if o[0] == "ct" and isinstance(o[3], int) and o[3] > 0:
                ct[1 if o[1] else 0].append(o[3])
        for slot in (0, 1):
            sfx = "-foil" if slot else ""
            g = {k: cents(row.get(k + sfx)) for k in GUIDE_KEYS}
            ct_low = min(ct[slot]) if ct[slot] else None
            us = int(round(usd[slot] * usd_to_eur)) if usd[slot] and usd_to_eur else None
            outside = [v for v in (ct_low, us) if v]
            trend = eur[slot]
            # Cardmarket's lowest offer, against everything else
            low = g["low"]
            if low and (not has_finish(finishes, slot)
                        or out_of_line(low, [v for k, v in g.items() if v and k != "low"] + ([trend] if trend else []) + outside,
                                       MIN_FIGURES_LOW) is not None):
                drop_low.setdefault(sid, [False, False])[slot] = True
                low = None
            if not trend:
                continue
            m = out_of_line(trend, [v for v in g.values() if v] + outside, MIN_FIGURES)
            if m is not None:
                fix.setdefault(sid, [None, None])[slot] = m
                if len(examples) < 400:
                    examples.append((trend - m, sid, slot, trend, m))
            elif not ct_low and not usd[slot] and not (g["low"] and g["low"] <= trend):
                thin[sid] = thin.get(sid, "") + ("f" if slot else "n")
    examples.sort(reverse=True)
    return {"fix": fix, "thin": thin, "drop_low": drop_low,
            "examples": [{"id": sid, "foil": slot, "trend": t, "now": m} for _, sid, slot, t, m in examples[:20]]}
