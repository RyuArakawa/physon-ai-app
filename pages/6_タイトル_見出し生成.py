import streamlit as st

from core import ui_components as ui
from prompts import title_generator

st.title("💡 タイトル・見出し生成")
st.caption("記事本文やトピックから、タイトル・見出しの候補を複数生成します。")

if not ui.render_api_key_gate():
    st.stop()

source_text = st.text_area(
    "記事本文またはトピック *", height=200, placeholder="タイトルを付けたい記事本文、またはトピックを入力してください"
)
count = st.number_input("生成する候補数", min_value=5, max_value=10, value=8)

if ui.render_generate_button():
    if not source_text.strip():
        st.warning("記事本文またはトピックを入力してください。")
    else:
        prompt = title_generator.build_prompt(source_text, int(count))
        gen_id = ui.generate_and_save(
            feature="title_generator",
            title=source_text.splitlines()[0] if source_text.strip() else "タイトル生成",
            input_summary={"source_text": source_text, "count": int(count)},
            prompt=prompt,
            system_instruction=title_generator.SYSTEM_INSTRUCTION,
            stream=False,
        )
        ui.set_last_result("title_generator", gen_id)

ui.render_last_result("title_generator", as_variants=True)
