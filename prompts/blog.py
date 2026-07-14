SYSTEM_INSTRUCTION = (
    "あなたはプロの日本語ブログライターです。"
    "読者にとって価値があり、自然で読みやすい文章を書いてください。"
    "出力は記事本文のみとし、「以下が記事です」等の前置き・後書きコメントは含めないでください。"
    "Markdown形式で、# タイトル、## 小見出しを使って構成してください。"
)

LENGTH_GUIDE = {
    "短め（600字程度）": "600字程度",
    "普通（1200字程度）": "1200字程度",
    "長め（2000字以上）": "2000字以上",
}

TONE_OPTIONS = ["丁寧", "カジュアル", "ビジネス調", "フレンドリー"]


def build_prompt(topic: str, keywords: str, audience: str, length: str, tone: str) -> str:
    return f"""以下の条件でブログ記事を執筆してください。

【トピック】
{topic}

【キーワード】
{keywords or "指定なし"}

【対象読者】
{audience or "指定なし"}

【文字数の目安】
{LENGTH_GUIDE.get(length, length)}

【トーン】
{tone}

タイトル（# 見出し）から始め、導入・本文（## 小見出しで複数セクションに分割）・まとめの構成で書いてください。
"""
