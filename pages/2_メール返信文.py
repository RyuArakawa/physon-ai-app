import streamlit as st

from core import ui_components as ui
from prompts import email_reply

st.title("📧 メール返信文")
st.caption("元のメール本文と返信の要点を入力すると、返信文の下書きを生成します。")

if not ui.render_api_key_gate():
    st.stop()

original_email = st.text_area("元のメール本文 *", height=200, placeholder="返信したいメールの本文を貼り付けてください")
reply_points = st.text_area("返信で伝えたい要点", height=100, placeholder="例: 来週の打ち合わせは了承、日程は火曜午後希望")
tone = st.selectbox("トーン", email_reply.TONE_PRESETS)

content_shown = False
if ui.render_generate_button():
    if not original_email.strip():
        st.warning("元のメール本文を入力してください。")
    else:
        prompt = email_reply.build_prompt(original_email, reply_points, tone)
        gen_id = ui.generate_and_save(
            feature="email_reply",
            title=original_email.splitlines()[0] if original_email.strip() else "メール返信文",
            input_summary={
                "original_email": original_email,
                "reply_points": reply_points,
                "tone": tone,
            },
            prompt=prompt,
            system_instruction=email_reply.SYSTEM_INSTRUCTION,
        )
        ui.set_last_result("email_reply", gen_id)
        content_shown = gen_id is not None

ui.render_last_result("email_reply", content_already_shown=content_shown)
