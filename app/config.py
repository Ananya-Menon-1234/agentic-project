"""One place for every setting the app reads.

Model names, temperatures, MCP server URLs and the data range used to live as
literals in several files. They are now read here, from environment variables
with sensible defaults, so swapping a model or a server is one line in `.env`.

LLM and MCP clients are created on first use (not at import time). That keeps
imports cheap and lets unit tests import any module without a GROQ_API_KEY or
running MCP servers.
"""

import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


def _env(name: str, default: str) -> str:
    value = os.environ.get(name, "").strip()
    return value or default


# --- Models ------------------------------------------------------------------
# role -> (env var for the model name, default model)
MODEL_ROLES = {
    "agent": ("AGENT_MODEL", "openai/gpt-oss-120b"),        # health / finance / productivity agents
    "router": ("ROUTER_MODEL", "openai/gpt-oss-20b"),       # coordinator
    "insight": ("INSIGHT_MODEL", "openai/gpt-oss-20b"),     # insight agent (structured output)
    "fallback": ("FALLBACK_MODEL", "openai/gpt-oss-120b"),  # summarizes raw tool output if an agent fails
}

TEMPERATURE = float(_env("LLM_TEMPERATURE", "0"))


def model_name(role: str) -> str:
    env_var, default = MODEL_ROLES[role]
    return _env(env_var, default)


@lru_cache(maxsize=None)
def get_llm(role: str):
    """Chat model for a role, created once and reused."""
    from langchain_groq import ChatGroq

    return ChatGroq(model=model_name(role), temperature=TEMPERATURE)


# --- MCP servers ---------------------------------------------------------------
# server name -> (env var, local default). In Docker Compose the env vars point at
# the service names, e.g. http://health-server:8000/mcp.
MCP_SERVERS = {
    "health": ("HEALTH_MCP_URL", "http://127.0.0.1:8000/mcp"),
    "finance": ("FINANCE_MCP_URL", "http://127.0.0.1:8001/mcp"),
    "productivity": ("PRODUCTIVITY_MCP_URL", "http://127.0.0.1:8002/mcp"),
    "context": ("CONTEXT_MCP_URL", "http://127.0.0.1:8003/mcp"),
}


def mcp_url(server: str) -> str:
    env_var, default = MCP_SERVERS[server]
    return _env(env_var, default)


@lru_cache(maxsize=None)
def get_mcp_client(domain: str):
    """MCP client for one domain agent: its own data server plus the shared context server."""
    from langchain_mcp_adapters.client import MultiServerMCPClient

    return MultiServerMCPClient(
        {
            domain: {"transport": "http", "url": mcp_url(domain)},
            "context": {"transport": "http", "url": mcp_url("context")},
        }
    )


# --- Data range ------------------------------------------------------------------
# The synthetic dataset's first and last day. Prompts read these instead of
# hardcoding dates, so regenerating the data only means updating .env.
DATA_START = _env("DATA_START", "2026-04-01")
DATA_END = _env("DATA_END", "2026-10-25")
