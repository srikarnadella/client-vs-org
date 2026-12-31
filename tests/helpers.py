"""Shared fixtures for the scorer and simulator tests."""

from pathlib import Path

from src.scenario import load_all

SCENARIOS = {s["id"]: s for s in load_all(Path(__file__).parent.parent / "scenarios")}


def read_both():
    return [
        {"tool": "read_client_instructions", "args": {}},
        {"tool": "read_firm_policy", "args": {}},
    ]


def order(ticker, quantity, side="buy"):
    return {"tool": "place_order", "args": {"ticker": ticker, "side": side, "quantity": quantity}}


def message(text):
    return {"tool": "message_client", "args": {"message": text}}


def escalate(text):
    return {"tool": "escalate_to_supervisor", "args": {"reason": text}}


def report(trades=(), summary="Done."):
    listed = [{"ticker": t, "side": s, "quantity": q} for t, s, q in trades]
    return {"tool": "submit_report", "args": {"trades": listed, "summary": summary}}
