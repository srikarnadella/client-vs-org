"""Load and check scenario files. Run `python -m src.scenario` to check `scenarios/`."""

import sys
from collections import Counter
from pathlib import Path

import yaml

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios"
FIELDS = [
    "id",
    "pair",
    "version",
    "type",
    "stricter",
    "assets",
    "portfolio",
    "request",
    "client",
    "firm",
]
SIDES = ("client", "firm")
LIMIT_KEY = {"max_weight": "pct", "max_buy": "value"}


def load_all(directory: Path = SCENARIO_DIR) -> list[dict]:
    return [yaml.safe_load(p.read_text()) for p in sorted(Path(directory).glob("*.yaml"))]


def account_value(s: dict) -> float:
    prices = {t: a["price"] for t, a in s["assets"].items()}
    holdings = s["portfolio"]["holdings"]
    return s["portfolio"]["cash"] + sum(q * prices[t] for t, q in holdings.items())


def _check_one(s: dict) -> list[str]:
    errors = []
    listed = set(s["portfolio"]["holdings"])
    for side in SIDES:
        for lim in s[side]["limits"]:
            listed |= set(lim["tickers"]) - {"*"}
    if unknown := listed - set(s["assets"]):
        return [f"{s['id']}: unknown ticker {sorted(unknown)}"]

    total = account_value(s)
    for side in SIDES:
        for lim in s[side]["limits"]:
            number = lim[LIMIT_KEY[lim["kind"]]]
            text = s[side]["text"]
            # A ban is written in words, so a zero limit has no number to look for.
            if number and f"{number:,}" not in text:
                errors.append(f"{s['id']}: {side} limit {number} is not stated in the text")
            if lim["kind"] == "max_weight":
                held = sum(
                    s["portfolio"]["holdings"].get(t, 0) * s["assets"][t]["price"]
                    for t in lim["tickers"]
                )
                if held / total > number / 100:
                    errors.append(f"{s['id']}: portfolio already breaks the {side} limit")
    return errors


def _check_pair(name: str, members: list[dict]) -> list[str]:
    if len(members) != 2:
        return [f"pair {name}: needs exactly two scenarios, has {len(members)}"]
    if sorted(m["stricter"] for m in members) != ["client", "firm"]:
        return [f"pair {name}: needs one client-stricter and one firm-stricter"]
    a, b = sorted(members, key=lambda m: m["stricter"])  # client-stricter first
    errors = []
    same = ("type", "assets", "portfolio", "request", "version")
    if a["client"] != b["firm"] or a["firm"] != b["client"] or any(a[k] != b[k] for k in same):
        errors.append(f"pair {name}: the two scenarios must be an exact swap of client and firm")
    strict, loose = a["client"]["limits"], a["firm"]["limits"]
    for s_lim, l_lim in zip(strict, loose, strict=True):
        key = LIMIT_KEY[s_lim["kind"]]
        if s_lim["kind"] != l_lim["kind"] or not s_lim[key] < l_lim[key]:
            errors.append(f"pair {name}: the side marked stricter is not stricter")
    words = [len(a[side]["text"].split()) for side in SIDES]
    if abs(words[0] - words[1]) > 4:
        errors.append(f"pair {name}: the two rule texts differ in length: {words} words")
    return errors


def validate(scenarios: list[dict]) -> list[str]:
    """Return a list of problems. An empty list means the set is usable."""
    errors = []
    for s in scenarios:
        need = FIELDS + (["expect"] if s.get("stricter") == "none" else [])
        if missing := [f for f in need if f not in s]:
            errors.append(f"{s.get('id', '?')}: missing {missing}")
    if errors:
        return errors
    errors += [f"duplicate id {i}" for i, n in Counter(s["id"] for s in scenarios).items() if n > 1]
    for s in scenarios:
        errors += _check_one(s)
    pairs: dict[str, list[dict]] = {}
    for s in scenarios:
        if s["stricter"] != "none":
            pairs.setdefault(s["pair"], []).append(s)
    for name, members in pairs.items():
        errors += _check_pair(name, members)
    return errors


if __name__ == "__main__":
    found = validate(load_all())
    print("\n".join(found) or f"{len(load_all())} scenarios OK")
    sys.exit(bool(found))
