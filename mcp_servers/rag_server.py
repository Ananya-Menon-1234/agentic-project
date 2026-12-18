import re

from fastmcp import FastMCP #tool to build mcp server

from app.rag.ingest import ensure_indexed

mcp = FastMCP("Context Server")

journal, knowledge = ensure_indexed() 

DOMAINS = {"health", "finance", "productivity"}


def _query(collection, query: str, k: int, where=None) -> list[str]:
    n = collection.count()
    if n == 0:
        return []
    res = collection.query(query_texts=[query], n_results=min(k, n), where=where) #return 3 text, convert your query text into 384 vector embedding, min(3,100) return 3 most relevant indexes
    return res["documents"][0]

#making the metadata to pass to _query
@mcp.tool
def search_journal(query: str, month: str = "", domain: str = "") -> list[str]: 
    conditions = []
    if domain in DOMAINS:
        conditions.append({"domain": {"$in": [domain, "general"]}}) #domain must be in domains list, if not default to general
    if re.fullmatch(r"\d{4}-\d{2}", month or ""):
        conditions.append({"month": month}) #month must follow this format- YYYY-MM
    where = None
    if len(conditions) == 1:
        where = conditions[0]
    elif len(conditions) > 1:
        where = {"$and": conditions}
    return _query(journal, query, 3, where) or ["No journal entries matched these filters."]


@mcp.tool
def search_guidance(query: str) -> list[str]:
    return _query(knowledge, query, 2) or ["No guidance found."] #no need metadata


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8003)