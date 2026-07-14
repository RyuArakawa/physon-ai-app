from prompts.tone_convert import TONE_PRESETS

SYSTEM_INSTRUCTION = (
    "あなたはビジネスメール作成の専門家です。"
    "元のメールの文脈と、返信で伝えたい要点を踏まえて、返信メールの本文を作成してください。"
    "出力は返信メールの本文のみとし、件名や宛名の再掲、元メールの引用は含めないでください。"
    "元メールと同じ言語で返信してください。"
)


def build_prompt(original_email: str, reply_points: str, tone: str) -> str:
    return f"""以下の元メールに対する返信メールの本文を作成してください。

【元のメール】
{original_email}

【返信で伝えたい要点】
{reply_points or "特になし（元メールへの一般的な返信）"}

【トーン】
{tone}

返信本文のみを出力してください。
"""
