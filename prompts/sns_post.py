from prompts.tone_convert import TONE_PRESETS

SYSTEM_INSTRUCTION = (
    "あなたはSNSマーケティングの専門家です。"
    "指定されたプラットフォームの文字数制限とハッシュタグの慣習を厳守してください。"
    "出力は「1. 」から始まる番号付きリストのみとし、説明文や前置きは含めないでください。"
)

PLATFORM_CONSTRAINTS = {
    "X（旧Twitter）": {
        "max_chars": 140,
        "notes": "140字以内で簡潔にまとめる。ハッシュタグは最大2〜3個を文末に付ける。",
    },
    "Instagram": {
        "max_chars": 2200,
        "notes": "改行を多用して読みやすくする。ハッシュタグは5〜10個程度を文末にまとめて付ける。",
    },
    "Facebook": {
        "max_chars": 1000,
        "notes": "やや丁寧な文体で、背景や文脈も含めて説明的に書く。ハッシュタグは0〜2個程度。",
    },
    "LinkedIn": {
        "max_chars": 1300,
        "notes": "ビジネス調で、箇条書きを活用してもよい。ハッシュタグは1〜3個程度、末尾に付ける。",
    },
}

PLATFORM_OPTIONS = list(PLATFORM_CONSTRAINTS.keys())


def build_prompt(source_text: str, platform: str, tone: str, variant_count: int) -> str:
    constraints = PLATFORM_CONSTRAINTS[platform]
    return f"""以下の内容をもとに、{platform}向けの投稿文を{variant_count}パターン作成してください。

【内容】
{source_text}

【トーン】
{tone}

【{platform}の投稿ルール】
- 文字数上限の目安: {constraints["max_chars"]}字
- {constraints["notes"]}

各案は「1. 」のように番号付きで、独立した投稿として出力してください。
"""
