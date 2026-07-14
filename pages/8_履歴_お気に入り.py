from datetime import date, timedelta

import streamlit as st

from core import db
from core import ui_components as ui

st.title("⭐ 履歴・お気に入り")
st.caption("これまでに生成した文章を、機能・お気に入り・期間・キーワードで絞り込んで確認できます。")

feature_options = ["すべて"] + list(ui.FEATURE_LABELS.keys())


def _feature_display(key: str) -> str:
    return "すべて" if key == "すべて" else ui.FEATURE_LABELS[key]


col1, col2 = st.columns([2, 1])
with col1:
    feature = st.selectbox("機能で絞り込み", feature_options, format_func=_feature_display)
with col2:
    favorites_only = st.checkbox("お気に入りのみ表示")

search = st.text_input("キーワード検索", placeholder="タイトルや本文に含まれる語句で検索")

use_date_filter = st.checkbox("期間で絞り込む")
date_from_str = date_to_str = None
if use_date_filter:
    default_range = (date.today() - timedelta(days=30), date.today())
    date_range = st.date_input("期間", value=default_range)
    if isinstance(date_range, tuple) and len(date_range) == 2:
        date_from_str = date_range[0].isoformat() + "T00:00:00"
        date_to_str = date_range[1].isoformat() + "T23:59:59"

generations = db.list_generations(
    feature=None if feature == "すべて" else feature,
    favorites_only=favorites_only,
    search=search or None,
    date_from=date_from_str,
    date_to=date_to_str,
)

st.caption(f"{len(generations)}件の履歴")
ui.render_history_list(generations)
