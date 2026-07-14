import streamlit as st

from core import ui_components as ui
from prompts import tone_convert

st.title("🎭 トーン変換")
st.caption("文章のトーン（丁寧・カジュアル・ビジネス調など）を変換します。")

if not ui.render_api_key_gate():
    st.stop()

text = st.text_area("変換したい文章 *", height=200, placeholder="ここに文章を貼り付けてください")

tone_choice = st.selectbox("目標のトーン", tone_convert.TONE_PRESETS + ["カスタム"])
if tone_choice == "カスタム":
    target_tone = st.text_input("カスタムトーンの説明", placeholder="例: 子供にもわかりやすい説明調")
else:
    target_tone = tone_choice

content_shown = False
if ui.render_generate_button():
    if not text.strip():
        st.warning("文章を入力してください。")
    elif not target_tone.strip():
        st.warning("目標のトーンを入力してください。")
    else:
        prompt = tone_convert.build_prompt(text, target_tone)
        gen_id = ui.generate_and_save(
            feature="tone_convert",
            title=text.splitlines()[0] if text.strip() else "トーン変換",
            input_summary={"text": text, "target_tone": target_tone},
            prompt=prompt,
            system_instruction=tone_convert.SYSTEM_INSTRUCTION,
        )
        ui.set_last_result("tone_convert", gen_id)
        content_shown = gen_id is not None

ui.render_last_result("tone_convert", content_already_shown=content_shown)
