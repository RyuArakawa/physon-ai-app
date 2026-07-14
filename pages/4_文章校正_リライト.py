import streamlit as st

from core import ui_components as ui
from prompts import proofread_rewrite

st.title("✅ 文章校正・リライト")
st.caption("文章を貼り付けると、誤字脱字の校正や、より読みやすい表現へのリライトを行います。")

if not ui.render_api_key_gate():
    st.stop()

text = st.text_area("校正・リライトしたい文章 *", height=250, placeholder="ここに文章を貼り付けてください")
mode = st.radio("モード", proofread_rewrite.MODE_OPTIONS, horizontal=True)

content_shown = False
if ui.render_generate_button():
    if not text.strip():
        st.warning("文章を入力してください。")
    else:
        prompt = proofread_rewrite.build_prompt(text, mode)
        gen_id = ui.generate_and_save(
            feature="proofread_rewrite",
            title=text.splitlines()[0] if text.strip() else "校正・リライト",
            input_summary={"text": text, "mode": mode},
            prompt=prompt,
            system_instruction=proofread_rewrite.SYSTEM_INSTRUCTION,
        )
        ui.set_last_result("proofread_rewrite", gen_id)
        content_shown = gen_id is not None

ui.render_last_result("proofread_rewrite", content_already_shown=content_shown)
