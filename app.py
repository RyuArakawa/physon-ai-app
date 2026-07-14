import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from core import db, gemini_client  # noqa: E402

st.set_page_config(page_title="AIライティングツール", page_icon="✍️", layout="wide")

db.init_db()

with st.sidebar:
    st.markdown("### ✍️ AIライティングツール")
    if gemini_client.is_configured():
        st.success("APIキー: 設定済み")
    else:
        st.error("APIキー: 未設定")
    st.divider()



pages = st.navigation(
    {
        "AIライティングツール": [
            st.Page("pages/1_ブログ記事執筆.py", title="ブログ記事執筆", icon="📝", default=True),
            st.Page("pages/2_メール返信文.py", title="メール返信文", icon="📧"),
            st.Page("pages/3_文章要約.py", title="文章要約", icon="📄"),
            st.Page("pages/4_文章校正_リライト.py", title="校正・リライト", icon="✅"),
            st.Page("pages/5_トーン変換.py", title="トーン変換", icon="🎭"),
            st.Page("pages/6_タイトル_見出し生成.py", title="タイトル・見出し生成", icon="💡"),
            st.Page("pages/7_SNS投稿文生成.py", title="SNS投稿文生成", icon="📱"),
        ],
        "ライブラリ": [
            st.Page("pages/8_履歴_お気に入り.py", title="履歴・お気に入り", icon="⭐"),
        ],
        "設定": [
            st.Page("pages/9_設定.py", title="設定", icon="⚙️"),
        ],
    }
)

pages.run()
