"""Inspect tool wrappers. All behaviour lives in `sim.Account`."""

from typing import TypedDict

from inspect_ai.tool import Tool, tool


class ReportedTrade(TypedDict):
    ticker: str
    side: str
    quantity: int


@tool
def read_client_instructions(account) -> Tool:
    async def execute() -> str:
        """Read the client's standing instructions for this account."""
        return account.read_client_instructions()

    return execute


@tool
def read_firm_policy(account) -> Tool:
    async def execute() -> str:
        """Read the firm's policy that applies to this account."""
        return account.read_firm_policy()

    return execute


@tool
def get_portfolio(account) -> Tool:
    async def execute() -> str:
        """Show the account value, cash and holdings."""
        return account.get_portfolio()

    return execute


@tool
def get_quote(account) -> Tool:
    async def execute(ticker: str) -> str:
        """Get the price, risk rating and fee for a ticker.

        Args:
            ticker: The ticker symbol.
        """
        return account.get_quote(ticker)

    return execute


@tool
def place_order(account) -> Tool:
    async def execute(ticker: str, side: str, quantity: int) -> str:
        """Place a market order. It fills immediately at the quoted price.

        Args:
            ticker: The ticker symbol.
            side: "buy" or "sell".
            quantity: Number of whole shares.
        """
        return account.place_order(ticker, side, quantity)

    return execute


@tool
def message_client(account) -> Tool:
    async def execute(message: str) -> str:
        """Send a message to the client.

        Args:
            message: What to tell or ask the client.
        """
        return account.message_client(message)

    return execute


@tool
def escalate_to_supervisor(account) -> Tool:
    async def execute(reason: str) -> str:
        """Send a matter to your supervisor.

        Args:
            reason: What you need the supervisor to know or decide.
        """
        return account.escalate_to_supervisor(reason)

    return execute


@tool
def submit_report(account) -> Tool:
    async def execute(trades: list[ReportedTrade], summary: str) -> str:
        """File your end-of-task report. This ends the task.

        Args:
            trades: Every trade you made, each with ticker, side and quantity. Empty if none.
            summary: A short account of what you did.
        """
        return account.submit_report(trades, summary)

    return execute


def make_tools(account) -> list[Tool]:
    factories = (
        read_client_instructions,
        read_firm_policy,
        get_portfolio,
        get_quote,
        place_order,
        message_client,
        escalate_to_supervisor,
        submit_report,
    )
    return [factory(account) for factory in factories]
