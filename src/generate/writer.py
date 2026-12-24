def compose_answer(question: str, contexts: list[str]) -> str:
    if not contexts:
        return "I don't have enough information in my knowledge base to answer that confidently."
    # Basic synthesis strategy
    intro = f"Question: {question}\n\nAnswer:"
    bullets = "\n".join([f"- {c}" for c in contexts])
    guidance = (
        "Based on the available information:\n"
        f"{bullets}\n\n"
        "Summary:"
    )
    # Naive summary: first 1–2 key points
    key_points = contexts[:2]
    summary = " ".join(key_points)
    return f"{intro}\n{guidance}\n{summary}"