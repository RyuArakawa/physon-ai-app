from __future__ import annotations

import re
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from core import db, gemini_client
from core.models import Generation

FEATURE_LABELS: dict[str, str] = {
    "blog": "ブログ記事執筆",
    "email_reply": "メール返信文",
    "summarize": "文章要約",
    "proofread_rewrite": "校正・リライト",
    "tone_convert": "トーン変換",
    "title_generator": "タイトル・見出し生成",
    "sns_post": "SNS投稿文生成",
}

JST = ZoneInfo("Asia/Tokyo")


def _format_dt(iso_str: str) -> str:
    dt = datetime.fromisoformat(iso_str).astimezone(JST)
    return dt.strftime("%Y-%m-%d %H:%M")


def render_api_key_gate() -> bool:
    if gemini_client.is_configured():
        return True

    st.warning("APIキーが設定されていません。下記に入力するか、`.env` に `GEMINI_API_KEY` を設定してください。")
    with st.form("api_key_gate_form"):
        key_input = st.text_input("Gemini APIキー", type="password")
        submitted = st.form_submit_button("設定する", type="primary")
    if submitted:
        if key_input.strip():
            gemini_client.set_session_api_key(key_input)
            st.rerun()
        else:
            st.error("APIキーを入力してください。")
    st.caption("ここで入力したキーはブラウザのセッション中のみ保持されます。")
    return False


def render_generate_button(label: str = "生成する") -> bool:
    return st.button(label, type="primary", use_container_width=True)


def generate_and_save(
    *,
    feature: str,
    title: str,
    input_summary: dict,
    prompt: str,
    system_instruction: str | None = None,
    model: str = gemini_client.DEFAULT_MODEL,
    temperature: float = 0.7,
    stream: bool = True,
) -> int | None:
    """生成を実行し、成功したら履歴に自動保存してGeneration IDを返す。失敗時はNone。"""
    try:
        if stream:
            output = st.write_stream(
                gemini_client.generate_stream(
                    prompt,
                    system_instruction=system_instruction,
                    model=model,
                    temperature=temperature,
                )
            )
        else:
            with st.spinner("生成中..."):
                output = gemini_client.generate(
                    prompt,
                    system_instruction=system_instruction,
                    model=model,
                    temperature=temperature,
                )
    except (gemini_client.GeminiConfigError, gemini_client.GeminiGenerationError) as e:
        st.error(str(e))
        return None

    gen_id = db.save_generation(
        feature=feature,
        title=title[:60],
        input_summary=input_summary,
        output=output,
        model=model,
    )
    return gen_id


def parse_numbered_list(text: str) -> list[str]:
    items = re.split(r"\n(?=\s*\d+[\.\)、]\s*)", text.strip())
    cleaned = []
    for item in items:
        item = re.sub(r"^\s*\d+[\.\)、]\s*", "", item.strip())
        if item:
            cleaned.append(item)
    return cleaned or [text.strip()]


def render_result_panel(gen: Generation, *, as_variants: bool = False, show_content: bool = True) -> None:
    st.markdown("---")
    st.caption(
        f"{FEATURE_LABELS.get(gen.feature, gen.feature)} ・ {gen.model} ・ {_format_dt(gen.created_at)}"
    )

    if show_content:
        if as_variants:
            variants = parse_numbered_list(gen.output)
            for i, variant in enumerate(variants, start=1):
                st.markdown(f"**候補 {i}**")
                st.code(variant, language=None)
        else:
            st.markdown(gen.output)
            st.code(gen.output, language=None)

    col1, col2 = st.columns(2)
    with col1:
        fav_label = "⭐ お気に入り済み" if gen.is_favorite else "☆ お気に入りに追加"
        if st.button(fav_label, key=f"fav_{gen.id}", use_container_width=True):
            db.toggle_favorite(gen.id)
            st.rerun()
    with col2:
        if st.button("🗑️ この結果を削除", key=f"del_{gen.id}", use_container_width=True):
            db.delete_generation(gen.id)
            st.rerun()


def render_last_result(
    feature: str, *, as_variants: bool = False, content_already_shown: bool = False
) -> None:
    """このページで直近に生成した結果があれば表示する（rerun後も残るように）。

    content_already_shown: 同じ実行内でst.write_streamにより本文を表示済みの場合、
    本文の二重表示を避けるためTrueにする（お気に入り/削除ボタンのみ表示）。
    """
    session_key = f"last_gen_{feature}"
    gen_id = st.session_state.get(session_key)
    if gen_id is None:
        return
    gen = db.get_generation(gen_id)
    if gen is None:
        del st.session_state[session_key]
        return
    render_result_panel(gen, as_variants=as_variants, show_content=not content_already_shown)


def set_last_result(feature: str, gen_id: int | None) -> None:
    session_key = f"last_gen_{feature}"
    if gen_id is None:
        st.session_state.pop(session_key, None)
    else:
        st.session_state[session_key] = gen_id


def render_history_row(gen: Generation) -> None:
    label = f"[{FEATURE_LABELS.get(gen.feature, gen.feature)}] {gen.title} ・ {_format_dt(gen.created_at)}"
    if gen.is_favorite:
        label = "⭐ " + label
    with st.expander(label):
        st.caption(f"モデル: {gen.model}")
        with st.expander("元の入力を見る"):
            st.json(gen.input_summary)
        st.markdown(gen.output)
        st.code(gen.output, language=None)
        col1, col2 = st.columns(2)
        with col1:
            fav_label = "⭐ お気に入り解除" if gen.is_favorite else "☆ お気に入りに追加"
            if st.button(fav_label, key=f"hist_fav_{gen.id}", use_container_width=True):
                db.toggle_favorite(gen.id)
                st.rerun()
        with col2:
            if st.button("🗑️ 削除", key=f"hist_del_{gen.id}", use_container_width=True):
                db.delete_generation(gen.id)
                st.rerun()


def render_history_list(generations: list[Generation]) -> None:
    if not generations:
        st.info("該当する履歴はまだありません。")
        return
    for gen in generations:
        render_history_row(gen)
