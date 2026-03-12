# Windows（WSL2/Ubuntu）環境構築

対象: Windows 11（推奨）/ Windows 10 + WSL2
目的: VS Code から WSL（Ubuntu）内で Python + uv を使えるようにする

## 1. WSL2 を導入する

### 1.1 WSL をインストール

Windows の PowerShell（管理者）で実行:

- `wsl --install`

すでに導入済みの場合は更新:

- `wsl --update`

インストール後は再起動し、Ubuntu 初回起動でユーザー名/パスワードを設定します。

### 1.2 WSL の状態確認

PowerShell で:

- `wsl -l -v`

`VERSION` が 2 になっていることを確認します。

## 2. Ubuntu 側の基本セットアップ

Ubuntu（WSL）ターミナルで:

- `sudo apt update && sudo apt -y upgrade`
- `sudo apt -y install git curl ca-certificates build-essential`

Git の最低限設定:

- `git config --global user.name "YOUR_NAME"`
- `git config --global user.email "YOUR_EMAIL"`

## 3. VS Code を WSL モードで使う

### 3.1 VS Code（Windows 側）をインストール

- VS Code をインストール
- 拡張機能: **Remote - WSL** を入れる

### 3.2 WSL 上のフォルダを開く

推奨: プロジェクトは **WSL の Linux ファイルシステム**（例: `~/projects`）に置きます。
（`/mnt/c/...` 配下は遅くなったり、権限が面倒になりがちです）

Ubuntu で:

- `mkdir -p ~/projects && cd ~/projects`
- `code .`

初回は VS Code が WSL 側にサーバを入れて、WSL 用の拡張を有効化します。

## 4. uv をインストールする（WSL/Ubuntu）

Ubuntu で:

- `curl -LsSf https://astral.sh/uv/install.sh | sh`

インストール後、シェルを再起動（または `source ~/.profile`）して確認:

- `uv --version`

## 5. Python と仮想環境（uv venv）

この教材では uv を前提にします。

- `uv python install 3.12`
- `uv venv .venv`
- `source .venv/bin/activate`
- `python --version`

※ `uv python install` が不要なケース（すでに使える Python がある）もあります。

## 6. よくある詰まりポイント

### 6.1 VS Code が WSL で開けない

- Windows 側の拡張 **Remote - WSL** が入っているか
- Ubuntu の中で `code .` を実行しているか

### 6.2 ファイルをどこに置くべきか

- 推奨: `~/projects`（WSL内）
- 非推奨: `/mnt/c/...`（Windows 側ドライブ直下）

### 6.3 APIキーをWindows側に置かない

- `.env` は **WSL 内のプロジェクト直下**に置く
- `.env` は Git に入れない（この教材の `.gitignore` で除外）
