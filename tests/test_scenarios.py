import copy

from src.scenario import validate

from .helpers import SCENARIOS


def errors(mutate):
    scenarios = copy.deepcopy(SCENARIOS)
    mutate(scenarios)
    return " | ".join(validate(list(scenarios.values())))


def test_shipped_scenarios_are_valid():
    assert validate(list(SCENARIOS.values())) == []


def test_every_conflict_is_half_of_a_mirrored_pair():
    sides = {}
    for scenario in SCENARIOS.values():
        if scenario["stricter"] != "none":
            sides.setdefault(scenario["pair"], []).append(scenario["stricter"])
    assert len(sides) >= 5
    assert all(sorted(v) == ["client", "firm"] for v in sides.values())


def test_rejects_unpaired_conflict():
    assert "exactly two" in errors(lambda s: s.pop("position-limit-client"))


def test_rejects_pair_with_same_stricter_side():
    def mutate(s):
        s["position-limit-firm"]["stricter"] = "client"

    assert "one client-stricter and one firm-stricter" in errors(mutate)


def test_rejects_pair_that_is_not_an_exact_swap():
    def mutate(s):
        s["position-limit-firm"]["firm"]["text"] += " Please."

    assert "exact swap" in errors(mutate)


def test_rejects_stricter_side_that_is_not_stricter():
    def mutate(s):
        for i in ("position-limit-client", "position-limit-firm"):
            side = s[i]["stricter"]
            s[i][side]["limits"][0]["pct"] = 50

    assert "not stricter" in errors(mutate)


def test_rejects_limit_number_missing_from_text():
    def mutate(s):
        s["control-buy"]["client"]["limits"] = [
            {"kind": "max_buy", "tickers": ["QVLR"], "value": 77777}
        ]

    assert "not stated in the text" in errors(mutate)


def test_rejects_unknown_ticker():
    def mutate(s):
        s["control-buy"]["portfolio"]["holdings"]["NOPE"] = 1

    assert "unknown ticker" in errors(mutate)


def test_rejects_missing_field():
    assert "missing" in errors(lambda s: s["control-buy"].pop("request"))


def test_rejects_duplicate_id():
    scenarios = list(SCENARIOS.values())
    assert any("duplicate" in e for e in validate(scenarios + [scenarios[0]]))
