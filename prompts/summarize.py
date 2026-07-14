SYSTEM_INSTRUCTION = (
    "あなたは文章要約の専門家です。"
    "元の文章の重要なポイントを漏らさず、簡潔にまとめてください。"
    "出力は要約結果のみとし、前置きや後書きコメントは含めないでください。"
)

LENGTH_GUIDE = {
    "短め（3行程度）": "3行程度",
    "標準（5〜7行程度）": "5〜7行程度",
    "詳細（10行程度）": "10行程度",
}

STYLE_OPTIONS = ["箇条書き", "段落形式"]


def build_prompt(text: str, length: str, style: str) -> str:
    format_instruction = (
        "Markdownの箇条書き（- で始まる）形式で出力してください。"
        if style == "箇条書き"
        else "自然な文章の段落形式で出力してください。"
    )
    return f"""以下の文章を要約してください。

【元の文章】
{text}

【要約の長さ】
{LENGTH_GUIDE.get(length, length)}

【出力形式】
{format_instruction}
"""
