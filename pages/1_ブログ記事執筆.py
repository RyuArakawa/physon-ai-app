import streamlit as st

from core import ui_components as ui
from prompts import blog

st.title("📝 ブログ記事執筆")
st.caption("トピックやキーワードを入力すると、ブログ記事の下書きを生成します。")

if not ui.render_api_key_gate():
    st.stop()

topic = st.text_input("トピック *", placeholder="例: リモートワークの生産性を上げる方法")
keywords = st.text_input("キーワード（カンマ区切り）", placeholder="例: リモートワーク, 生産性, 集中力")
audience = st.text_input("対象読者", placeholder="例: 在宅勤務を始めたばかりの会社員")

col1, col2 = st.columns(2)
with col1:
    length = st.selectbox("長さ", list(blog.LENGTH_GUIDE.keys()), index=1)
with col2:
    tone = st.selectbox("トーン", blog.TONE_OPTIONS)

content_shown = False
if ui.render_generate_button():
    if not topic.strip():
        st.warning("トピックを入力してください。")
    else:
        prompt = blog.build_prompt(topic, keywords, audience, length, tone)
        gen_id = ui.generate_and_save(
            feature="blog",
            title=topic,
            input_summary={
                "topic": topic,
                "keywords": keywords,
                "audience": audience,
                "length": length,
                "tone": tone,
            },
            prompt=prompt,
            system_instruction=blog.SYSTEM_INSTRUCTION,
        )
        ui.set_last_result("blog", gen_id)
        content_shown = gen_id is not None

ui.render_last_result("blog", content_already_shown=content_shown)
