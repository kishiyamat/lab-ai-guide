# lab-ai-tutorial

研究室向けの「AIアプリケーション開発」教材（Markdown）です。

- 前提: Linux + VS Code
- Pythonパッケージ管理: **uv 前提**
- 生成AI API章: **APIキー管理・漏洩防止**を中心
- Webアプリ: **Streamlit + デプロイ**まで
- 追加トピック: **自然言語処理（NLP）**（前処理〜埋め込み〜transformersの概観）

## 使い方

- 教材全体 ToC: [docs/README.md](docs/README.md)
- カリキュラム目次: [docs/00_curriculum_v3.md](docs/00_curriculum_v3.md)
- 12回授業シラバス: [docs/01_syllabus_12.md](docs/01_syllabus_12.md)
- 章別資料: [docs/chapters](docs/chapters)
- 環境構築（OS別）: [docs/setup/README.md](docs/setup/README.md)

## 環境構築（uv + Makefile）

このリポジトリは **uv** を前提にしています。

前提:

- uv がインストール済み（OS別手順は [docs/setup/README.md](docs/setup/README.md)）

### 最小手順（推奨）

```bash
make sync
source .venv/bin/activate
```

- 依存関係は [pyproject.toml](pyproject.toml) に定義します。
- 再現性のため、ロックファイルの [uv.lock](uv.lock) をコミットします。

### よく使うコマンド

```bash
# 依存を同期（.venv 作成→ sync）
make sync

# いったん全部消して作り直す
make clean && make sync

# NLP 章（第7章）向けの追加依存を入れる
make sync-nlp

# 見出し検査（docs/chapters）
make check-headers
```

## 重要: APIキーの取り扱い

- `.env` は Git 管理しない（`.gitignore` 済み）
- 共有資料・ログ・スクショにキーを載せない
- 公開リポジトリに push する前に `git status` と差分を確認