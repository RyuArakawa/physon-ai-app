# AIライティングツール

Gemini APIを使った個人用のAIライティングツールです。ブログ記事執筆、メール返信文作成、文章要約、校正・リライト、トーン変換、タイトル生成、SNS投稿文生成の7つのツールをまとめています。

## セットアップ

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# .env を編集して GEMINI_API_KEY にAPIキーを設定
```

Gemini APIキーは [Google AI Studio](https://aistudio.google.com/) から取得できます。

## 起動

```bash
streamlit run app.py
```

ブラウザで `http://localhost:8501` が開きます。

## 機能

- 📝 ブログ記事執筆
- 📧 メール返信文
- 📄 文章要約
- ✅ 文章校正・リライト
- 🎭 トーン変換
- 💡 タイトル・見出し生成
- 📱 SNS投稿文生成
- ⭐ 履歴・お気に入り（過去の生成結果を機能・お気に入り・期間・キーワードで絞り込み表示）
- ⚙️ 設定（APIキー状態、使用モデル、保存データの確認）

生成結果は `data/app_history.db`（SQLite）に自動保存されます。認証機能はなく、個人用ローカルツールとして動作します。