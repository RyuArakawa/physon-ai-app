SYSTEM_INSTRUCTION = (
    "あなたは日本語校正・編集の専門家です。"
    "指定された出力フォーマットの見出しを正確に使い、それ以外の前置き・後書きコメントは含めないでください。"
)

MODE_PROOFREAD_ONLY = "校正のみ"
MODE_PROOFREAD_AND_REWRITE = "校正+リライト"

MODE_OPTIONS = [MODE_PROOFREAD_ONLY, MODE_PROOFREAD_AND_REWRITE]


def build_prompt(text: str, mode: str) -> str:
    if mode == MODE_PROOFREAD_ONLY:
        return f"""以下の文章の誤字脱字・文法的な誤りのみを修正してください。文章の構成や表現は基本的に変更しないでください。

【元の文章】
{text}

以下の見出し形式で出力してください。

## 修正版
（誤字脱字・文法を修正した文章）
"""
    return f"""以下の文章を校正し、さらに読みやすくリライトしてください。

【元の文章】
{text}

以下の見出し形式で出力してください。

## 修正版
（誤字脱字・文法のみを修正した文章）

## リライト版
（より自然で読みやすくなるよう表現を改善した文章）

## 変更点の説明
（何をどう変更したか、箇条書きで簡潔に）
"""
