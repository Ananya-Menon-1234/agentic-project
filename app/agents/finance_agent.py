from langchain.agents import create_agent

from app.agents.context_rules import context_rules
from app.config import DATA_END, DATA_START, get_llm, get_mcp_client

FINANCE_SYSTEM_PROMPT = (
    "You are the finance agent. You have these tools:\n"
    "- get_finance_data(days, start_date, end_date): raw daily records\n"
    "- get_finance_stats(days, start_date, end_date): averages/min/max plus latest balance\n"
    "- compare_finance_trend(days, start_date, end_date): first half vs second half of one period\n"
    "- compare_finance_periods(start_a, end_a, start_b, end_b): two separate periods, e.g. April vs July\n\n"
    f"The data covers {DATA_START} to {DATA_END}. For a named month, call get_finance_stats "
    "with start_date and end_date, for example July = 2026-07-01 to 2026-07-31. To compare "
    "two months, call compare_finance_periods. Use `days` only for relative windows: "
    "'this week'=7, 'past two weeks'=14, 'this month' or 'recently'=30. If no timeframe is "
    "given, use days=30. If a tool returns an error, say so and mention the available range.\n\n"
    "After calling a tool, respond with a short 3-4 sentence verdict citing concrete numbers "
    "(spend, savings rate, credit utilization, financial stress). No tables, no markdown "
    "headers, no emoji."
)


async def create_finance_agent():
    tools = await get_mcp_client("finance").get_tools()

    agent = create_agent(
        model=get_llm("agent"),
        tools=tools,
        system_prompt=FINANCE_SYSTEM_PROMPT + context_rules("finance"),
    )

    return agent