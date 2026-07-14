# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Gemini API（`google-genai`）を使った個人用のStreamlit製AIライティングツール。ブログ記事執筆、メール返信文、文章要約、校正・リライト、トーン変換、タイトル生成、SNS投稿文生成の7機能に加えて、生成履歴・お気に入り管理を提供する。認証機能はなく、ローカルのみで動くシングルユーザーツール。

## Commands

```bash
# セットアップ
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # .env に GEMINI_API_KEY を設定

# 起動（保存すると自動リロードされる）
streamlit run app.py
```

テスト・lint・型チェックの設定は現状存在しない。

## Architecture

各機能は3層に分かれ、どの機能も同じパターンを繰り返す。新機能を追加する際もこのパターンに従うこと。

1. **`prompts/<feature>.py`** — その機能固有のプロンプト定義。`SYSTEM_INSTRUCTION`（定数）と `build_prompt(...)`（引数からプロンプト文字列を組み立てる関数）を持つ。LLMロジックはここに閉じ込め、UIコードとは分離する。
2. **`pages/N_<機能名>.py`** — Streamlitの入力フォームを描画し、`prompts`モジュールで組み立てたプロンプトを`core.ui_components.generate_and_save()`に渡す。`st.navigation`で使われるファイル名の連番（`1_`〜`9_`）がサイドバーの表示順を決めるため、ページ追加時は末尾の番号を使う。
3. **`core/`** — 横断的な共通処理。
   - `gemini_client.py` — `genai.Client`のラップ。`generate()`（同期）と`generate_stream()`（ストリーミング）を提供し、`APIError`を`GeminiGenerationError`に変換する。`DEFAULT_MODEL`／`AVAILABLE_MODELS`をここで一元管理。
   - `ui_components.py` — 全ページ共通のUI部品とフロー制御。`render_api_key_gate()`（未設定ならブロック）、`generate_and_save()`（生成→`db`への自動保存→Generation ID返却。失敗時は`st.error`を出して`None`を返す）、`render_last_result()`（`st.rerun()`後も直近の結果を保持して再表示するための`st.session_state`管理）。
   - `db.py` — SQLite（`data/app_history.db`）への生成履歴の永続化。`@st.cache_resource`でコネクションをキャッシュ。スキーマは起動時（`app.py`の`db.init_db()`）に`CREATE TABLE IF NOT EXISTS`で作成。
   - `models.py` — `Generation`データクラス（DBの行とアプリコードの橋渡し）。

`app.py`はエントリーポイントで、`st.navigation`によるページ登録とサイドバーのAPIキー状態表示のみを担当し、機能ロジックは持たない。

### 新機能追加の型

1. `prompts/<feature>.py`を作り`SYSTEM_INSTRUCTION`と`build_prompt()`を定義
2. `pages/N_<name>.py`を作り、フォーム入力 → `ui.render_generate_button()` → `ui.generate_and_save(feature=..., prompt=..., system_instruction=...)` → `ui.set_last_result()` → `ui.render_last_result()`という流れを実装
3. `app.py`の`st.navigation`にページを追加
4. 履歴表示のラベル用に`core/ui_components.py`の`FEATURE_LABELS`に機能名を追加

### Gemini モデルについて

無料枠のAPIキーではモデルごとに利用可否・レート制限が変動しやすい（新規ユーザーに提供されないモデルがある、混雑で一時的に失敗する等）。`gemini-flash-latest`/`gemini-pro-latest`/`gemini-flash-lite-latest`のような「latest」エイリアスを使うと個別モデルの廃止に強い。モデル変更は`core/gemini_client.py`の`DEFAULT_MODEL`/`AVAILABLE_MODELS`のみで完結する。
