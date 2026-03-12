# 第4章 Webアプリケーション開発（Streamlit）

## 目的

この章のゴールは「入力→処理→出力のUIを作り、デプロイまでの“運用の入口”を体験する」ことです。

| 段階 | 到達基準（できること） | 観察ポイント（例） |
|---|---|---|
| 1 | Streamlitで最小UI（入力・ボタン・表示）を作ってローカルで動かせる | `streamlit run app.py`で動き、入力が空ならエラー表示できる |
| 2 | `st.session_state`で状態を扱い、重い処理のキャッシュの目的を説明できる | 再実行モデルを説明し、履歴が保持できる |
| 3 | Community Cloudでデプロイでき、ログ/Secrets/再ビルドでトラブルシュートできる | 依存・起動・Secretsのどこで詰まったか切り分けられる |

## 到達目標（チェック）

- フレームワークとライブラリの違いを説明できる
- Streamlitで「入力→処理→出力」の最小UIを作れる
- Streamlitの実行モデル（再実行・状態）を理解して、ハマりどころを避けられる
- Streamlit Community Cloudで「デプロイとは何か（ビルド/起動/ログ/Secrets）」を説明できる

## 4.1 フレームワーク概念

この章で使う Streamlit は、Pythonで画面を作るための**フレームワーク**です。
まずは「部品として呼ぶライブラリ」と「流れを用意するフレームワーク」の違いだけ押さえてください。

| 項目 | 説明 |
|---|---|
| ライブラリ | 自分のコードが必要な箇所で呼び出す。主導権は自分にある |
| フレームワーク | フレームワークが枠組みを提供し、必要箇所をこちらが埋める。主導権はフレームワーク側にある |
| この章の狙い | まず「見える形（UI）」を作り、後から処理（AI/分析）を差し込めるようにする |

## 4.2 Streamlit最小構成（設計方針）

- 画面は基本的に「上から下へ」実行され、操作のたびに再実行される
- Streamlitの最大の特徴は「ボタンを押すなどの操作をするたびに、スクリプト全体が上から下まで再実行される」ことです。そのため普通の変数は操作のたびにリセットされます
- UIは「入力（text_input等）→ボタン等のトリガ→結果表示（write等）」で組む
- 状態が必要な場合は `st.session_state` を使う（Streamlitで「再実行されても消えない値」を保存する仕組み）
- 重い処理はキャッシュを検討（`st.cache_data` / `st.cache_resource`）

まずは「再実行される」とは何かを自分の目で確認してみてください。

```python
import streamlit as st

count = 0
count += 1
st.write(f"count = {count}")
```

この状態で保存し、画面を操作すると `count` が毎回 1 に戻ります。これが Streamlit の再実行モデルです。

```mermaid
flowchart TD
	A[ユーザが入力やボタン操作をする] --> B[Streamlit がスクリプトを先頭から再実行する]
	B --> C[通常の変数は初期値に戻る]
	B --> D[session_state は前回の値を保持する]
	C --> E[画面を再描画する]
	D --> E
```

`session_state` やキャッシュの使い分けは [Streamlitの使い方の細かいところ（Zenn）](https://zenn.dev/ohtaman/articles/streamlit_tips) にTipsがまとまっています。

### 4.2.1 最小UIパターン

Streamlitは基本的に次の3点セットで組みます。

1) 入力: `st.text_input` / `st.text_area` / `st.file_uploader`
2) トリガ: `st.button`
3) 出力: `st.write` / `st.json` / `st.table`

## 4.3 ローカル実行の最小手順

### ステップ1: プロジェクトを用意する

第3章の `uv` ハンズオンで `uv init` したプロジェクトがあればそのまま使えます。なければ以下で新しく作ります:

```bash
mkdir my-streamlit && cd my-streamlit
uv init
```

### ステップ2: Streamlitを追加する

```bash
uv add streamlit
```

### ステップ3: `app.py` を作成する

プロジェクト直下に `app.py` を作ります（VS Code でも `cat` でもOK）:

```python
import streamlit as st

st.title("My App")
st.write("Hello, Streamlit!")
```

> [!NOTE]
> `import streamlit as st` は「streamlitを読み込んで、`st` という短い名前で使えるようにする」という意味です。`as` は「別名を付ける」キーワードです

### ステップ4: 起動する

```bash
uv run streamlit run app.py
```

ブラウザが開き（または `http://localhost:8501` にアクセスし）、画面に "My App" と "Hello, Streamlit!" が表示されれば成功です。終了するにはターミナルで `Ctrl+C` を押します。

> **ポイント**: `uv run` を付けることで、プロジェクトの `.venv` にインストールした streamlit が使われます。`uv run` なしで `streamlit run app.py` とすると「コマンドが見つからない」エラーになることがあります。

> [!WARNING]
> `streamlit: command not found` が出た場合は、`uv run` を付け忘れていないか確認してください。
> 誤: `streamlit run app.py`
> 正: `uv run streamlit run app.py`

※ ここでは「動くUI」を最優先にします。AI API接続やキー管理はこの章では扱いません。

### 4.3.1 `app.py` の最小例

```python
import streamlit as st


st.title("My App")

text = st.text_area("入力")

if st.button("実行"):
	if not text.strip():
		st.error("入力が空です")
	else:
		st.write({"length": len(text), "preview": text[:50]})
```

ポイント:

- `st.button` を押した時だけ処理したい部分を `if` の中に入れる
- “入力が空”などの例外ケースを先に潰す（UIが壊れにくい）

### 4.3.2 状態保持（入力履歴）の最小例

Streamlitは再実行されるため、通常の変数は消えます。必要なら `st.session_state` を使います。
たとえば `history = []` のような普通の変数だけで履歴を持つと、ボタンを押すたびに空に戻ってしまいます。
「再実行されても残したい値」を `st.session_state` に入れる、と覚えると整理しやすいです。

いきなり完成版を見るより、壊れている例と見比べる方が理解しやすいです。

```python
import streamlit as st

count = 0
if st.button("カウント"):
	count += 1
st.write(f"count = {count}")
```

この例では、ボタンを何回押しても `count = 1` から進みません。そこで `st.session_state` を使います。

```python
import streamlit as st


if "history" not in st.session_state:
	st.session_state.history = []

text = st.text_input("1行入力")

if st.button("追加"):
	if text.strip():
		st.session_state.history.append(text.strip())

st.write(st.session_state.history)
```

## 4.4 デプロイ（Streamlit Community Cloud）における留意点

ローカルで動いたアプリを、URLで他人と共有したい時にデプロイします。Community Cloud を使うと、GitHub 上のコードから Web アプリを公開できます。

Community Cloudは「GitHub（コード共有サービス）上のコードを、クラウド上でビルドして起動する」仕組みです。

ここで使う用語を表で整理します。

| 用語 | 意味 | 初学者が見るポイント |
|---|---|---|
| ビルド | 実行に必要なライブラリを入れて環境を作ること | 依存が不明確だと失敗する |
| 起動 | `app.py` などのエントリポイントを実際に動かし始めること | 起動コマンドやファイル指定が重要 |
| ログ | 実行中に出たメッセージやエラーの記録 | 起動ログや例外ログがデバッグの入口になる |
| Secrets / 環境変数 | APIキーのような秘密情報を、コードに書かずに渡す仕組み | コードやGitに置かず、デプロイ先で設定する |
| 再ビルド | 依存更新や設定変更後にもう一度ビルドすること | 反映されない時に疑う |

用語だけ先に押さえる:

- **ローカル**: 自分のPC上で実行
- **デプロイ**: クラウド上に配置して、URLで他人が触れる状態にする
- **環境変数/Secrets**: 置き場所を分けて秘密情報を渡す仕組み

### 4.4.1 デプロイの最小チェックリスト（Community Cloud）

1) GitHubにリポジトリがある（public/privateは運用に合わせる）
2) `pyproject.toml` と `uv.lock` がコミットされている
3) `.env` がコミットされていない（`.gitignore` という除外設定に入っている）
4) 起動するファイル（例: `app.py`）がリポジトリ直下にある
5) SecretsにAPIキー等を設定する（第5章のキー管理と同じ発想）
6) 反映されない時は再ビルドし、起動ログを見直す

### 4.4.2 典型的な失敗要因（ログによる切り分け）

| 失敗要因 | ログで見えるサイン | 最初にやること |
|---|---|---|
| 依存関係が入らない | `install failed` が出る | `uv.lock` があるか、`pyproject.toml` に依存が書かれているか確認する |
| 起動ファイルが違う | `No such file` や `cannot import` が出る | ファイル名や配置を確認する |
| Secrets が未設定 | `401/403` や `API key missing` が出る | Secrets を設定し、必要なら再ビルドする |

Community Cloudへのデプロイにおける設計・運用面の詳しい知見は [社内向けStreamlitのデプロイの現実解（Zenn）](https://zenn.dev/dataheroes/articles/2eae5a5ad92534) を参照してください。

## 演習課題

- 最小UI（入力/ボタン/結果表示）を作る
- `st.session_state` を使って入力履歴を保持する
- （任意）キャッシュを入れて、実行が速くなる/挙動が変わることを確認する

（任意）キャッシュの最小:

ここで使う `@st.cache_data` は、第3章 3.5.3 で触れた**デコレータ**です。
「この関数は同じ入力なら結果を再利用してよい」とStreamlitに伝えています。

```python
import streamlit as st


@st.cache_data
def heavy(x: str) -> str:
	return x.upper()


st.write(heavy("hello"))
```

> [!NOTE]
> `@st.cache_data` は「デコレータ」という機能です。関数の上に `@` を付けると、その関数の動作を拡張できます。ここでは「同じ入力なら結果をキャッシュ（保存）して再計算しない」という意味です

## 課題（任意）

- Community Cloudにデプロイした場合の「設定手順（どこに何を入れたか）」をメモする
- うまくいかなかった場合の「ログ→原因→対処」を1つだけ記録する

## 参考文献

- [Zenn - 君には今から3時間で機械学習Webアプリを作ってもらうよ](https://zenn.dev/alivelimb/articles/20220528-streamlit-ml-app) — Streamlitで短時間にWebアプリを作る実践記事
- [Zenn - Streamlitの使い方の細かいところ](https://zenn.dev/ohtaman/articles/streamlit_tips) — `session_state` やキャッシュなど細かいTipsまとめ
- [Zenn - [streamlit] Pythonで機械学習アプリを作ってみよう.vol01](https://zenn.dev/littledarwin/articles/8b5372e2f2c249) — Streamlitで入力→処理→出力のUIを構築するチュートリアル
- [Zenn - 社内向けStreamlitのデプロイの現実解](https://zenn.dev/dataheroes/articles/2eae5a5ad92534) — デプロイ時の設計・運用面の知見
- [Zenn - Streamlit公式Skillsでベストプラクティスに沿ったアプリを瞬時に構築](https://zenn.dev/datum_studio/articles/f202b8075f1b1b) — Streamlit公式が推奨するベストプラクティス
