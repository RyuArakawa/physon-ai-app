import streamlit as st

from core import ui_components as ui
from prompts import summarize

st.title("📄 文章要約")
st.caption("長い文章を貼り付けると、指定した長さ・形式で要約します。")

if not ui.render_api_key_gate():
    st.stop()

text = st.text_area("要約したい文章 *", height=250, placeholder="ここに要約したい文章を貼り付けてください")

col1, col2 = st.columns(2)
with col1:
    length = st.selectbox("要約の長さ", list(summarize.LENGTH_GUIDE.keys()), index=1)
with col2:
    style = st.radio("出力形式", summarize.STYLE_OPTIONS, horizontal=True)

content_shown = False
if ui.render_generate_button():
    if not text.strip():
        st.warning("要約したい文章を入力してください。")
    else:
        prompt = summarize.build_prompt(text, length, style)
        gen_id = ui.generate_and_save(
            feature="summarize",
            title=text.splitlines()[0] if text.strip() else "文章要約",
            input_summary={"text": text, "length": length, "style": style},
            prompt=prompt,
            system_instruction=summarize.SYSTEM_INSTRUCTION,
        )
        ui.set_last_result("summarize", gen_id)
        content_shown = gen_id is not None

ui.render_last_result("summarize", content_already_shown=content_shown)
