def context_rules(domain: str) -> str:
    return (
        "\n\nYou also have two optional context tools. Numbers ALWAYS come from the "
        "data tools above.\n"
        f"- search_journal(query, month, domain): the user's diary entries. Use it ONLY "
        "when the question asks WHY something happened or what was going on in a period. "
        f"Pass month as YYYY-MM when one month is named, and domain='{domain}'.\n"
        "- search_guidance(query): general guidance. Use it ONLY when the question asks "
        "what a metric means, what is normal, warning signs, or what to do.\n"
        "If the question needs neither, do not call them. If you used them, add ONE final "
        "sentence starting with 'Context:' that uses only what the tool returned. "
        "Never invent causes."
    )