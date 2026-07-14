import streamlit as st

from core import db, gemini_client

st.title("⚙️ 設定")

st.subheader("APIキー")
if gemini_client.is_configured():
    st.success("Gemini APIキーが設定されています。")
else:
    st.error("Gemini APIキーが設定されていません。")
    st.markdown(
        "プロジェクト直下に `.env` ファイルを作成し、以下のように記述してください（`.env.example` を参考にしてください）。\n\n"
        "```\nGEMINI_API_KEY=your_api_key_here\n```\n\n"
        "設定後はアプリの再起動が必要です。"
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
