# macOS 環境構築

対象: macOS（Apple Silicon / Intel どちらでも）
目的: VS Code + Python + uv で教材を進められる状態にする

## 1. 開発ツールを入れる

### 1.1 Xcode Command Line Tools

ターミナルで:

- `xcode-select --install`

### 1.2 Homebrew

Homebrew が未導入なら、公式手順で導入します。
導入後、`brew --version` が通ることを確認します。

## 2. VS Code と拡張

- VS Code をインストール
- 拡張機能: **Python**（Microsoft）を入れる

## 3. Git の設定

- `git --version`
- `git config --global user.name "YOUR_NAME"`
- `git config --global user.email "YOUR_EMAIL"`

（任意）GitHub へ push するなら SSH 鍵を作る:

- `ssh-keygen -t ed25519 -C "YOUR_EMAIL"`

## 4. uv をインストールする

Homebrew で:

- `brew install uv`

確認:

- `uv --version`

## 5. Python と仮想環境（uv venv）

- `uv python install 3.12`
- `uv venv .venv`
- `source .venv/bin/activate`
- `python --version`

## 6. プロジェクトの作り方（最小）

例:

- `mkdir -p ~/projects/my-ai-app && cd ~/projects/my-ai-app`
- `uv venv .venv && source .venv/bin/activate`
- `uv init`
- `uv add python-dotenv httpx`

## 7. APIキーの取り扱い（重要）

- `.env` は Git 管理しない（`.gitignore` で除外）
- 共有資料/ログ/スクリーンショットにキーを載せない
- デプロイ時はサービス側の環境変数に設定する
