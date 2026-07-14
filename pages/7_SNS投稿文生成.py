import streamlit as st

from core import ui_components as ui
from prompts import sns_post

st.title("📱 SNS投稿文生成")
st.caption("元になる内容から、プラットフォームごとの文字数・慣習に合わせた投稿文を生成します。")

if not ui.render_api_key_gate():
    st.stop()

source_text = st.text_area("投稿のもとになる内容 *", height=200, placeholder="伝えたい内容やブログ記事の要約などを入力してください")

col1, col2, col3 = st.columns(3)
with col1:
    platform = st.selectbox("プラットフォーム", sns_post.PLATFORM_OPTIONS)
with col2:
    tone = st.selectbox("トーン", sns_post.TONE_PRESETS)
with col3:
    variant_count = st.number_input("生成する案の数", min_value=1, max_value=5, value=3)

if ui.render_generate_button():
    if not source_text.strip():
        st.warning("投稿のもとになる内容を入力してください。")
    else:
        prompt = sns_post.build_prompt(source_text, platform, tone, int(variant_count))
        gen_id = ui.generate_and_save(
            feature="sns_post",
            title=source_text.splitlines()[0] if source_text.strip() else "SNS投稿文",
            input_summary={
                "source_text": source_text,
                "platform": platform,
                "tone": tone,
                "variant_count": int(variant_count),
            },
            prompt=prompt,
            system_instruction=sns_post.SYSTEM_INSTRUCTION,
            stream=False,
        )
        ui.set_last_result("sns_post", gen_id)

ui.render_last_result("sns_post", as_variants=True)
