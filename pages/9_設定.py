import streamlit as st

from core import db, gemini_client

st.title("⚙️ 設定")

st.subheader("APIキー")
if gemini_client.is_configured():
    st.success("Gemini APIキーが設定されています。")
    if gemini_client.has_session_api_key():
        st.caption("このブラウザセッションで入力したAPIキーを使用中です。")
        if st.button("このセッションのAPIキーをクリア"):
            gemini_client.clear_session_api_key()
            st.rerun()
else:
    st.error("Gemini APIキーが設定されていません。")

with st.form("settings_api_key_form"):
    key_input = st.text_input("Gemini APIキーを入力（このセッションのみ有効）", type="password")
    submitted = st.form_submit_button("設定する")
if submitted:
    if key_input.strip():
        gemini_client.set_session_api_key(key_input)
        st.success("APIキーを設定しました。")
        st.rerun()
    else:
        st.error("APIキーを入力してください。")

st.caption(
    "ここで入力したキーはブラウザを閉じる・再読み込みすると失われます。"
    "永続的に設定したい場合はプロジェクト直下の `.env` に `GEMINI_API_KEY=...` を記述してください"
    "（`.env.example` を参考にしてください）。"
)

st.subheader("使用モデル")
st.write(f"現在のデフォルトモデル: `{gemini_client.DEFAULT_MODEL}`")
st.caption("モデルを変更する場合は `core/gemini_client.py` の `DEFAULT_MODEL` を編集してください。")
st.caption(f"利用可能なモデル: {', '.join(gemini_client.AVAILABLE_MODELS)}")

st.subheader("データ")
col1, col2 = st.columns(2)
with col1:
    st.metric("保存された生成件数", db.count_all())
with col2:
    st.metric("お気に入り件数", db.count_favorites())
st.caption(f"履歴データベースの保存場所: `{db.DB_PATH}`")
