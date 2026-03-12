# 第5章 生成AIの基礎およびAPI利用（キー管理を含む）

## 目的

この章のゴールは「LLMを“安全に”使う基本動作（プロンプト/I-O固定/キー管理/HTTP呼び出し）」を身につけることです。

| 段階 | 到達基準（できること） | 観察ポイント（例） |
|---|---|---|
| 1 | LLMの得意/不得意を説明し、APIキーをコード外（環境変数や `.env` という設定ファイル）に置ける | `.env` を変更履歴の対象に入れない運用を説明できる |
| 2 | プロンプトを「指示/入力/出力形式」に分け、JSON等で出力形式を固定できる | 必須キー/欠損時の扱いを指定できる |
| 3 | HTTPエラー（401/429/500等）を想定し、最小の評価軸で改善サイクルを回せる | before/afterログを残し、失敗時の扱いを決めている |

## 到達目標（チェック）

- 生成AI（LLM）が得意/不得意を説明できる
- プロンプトを「指示/入力/出力形式」に分けられる
- 期待出力のフォーマットを固定できる
- PythonからLLM APIを呼び出し、レスポンスを取得できる
- LLMの出力を検証し、期待と違う場合にエラーとして扱える

## 本章の前提（重要）

- LLM（Large Language Model = 大規模言語モデル）は、ChatGPT のような文章生成モデルを指します。プロバイダは自由で、OpenAI固定ではありません
- ただし **APIキーはパスワード同等**。取り扱いを最優先します
- “それっぽい出力”が出ても、**正しさは保証されない**（検証の仕組みが必要）

## 5.1 生成AI（LLM）の特性（適用範囲の整理）

最初に強く意識してほしいのは、「もっともらしい文章が返ってきても、正しいとは限らない」という点です。生成AIは、間違った内容を自然な文体で返すことがあります。

| 観点 | 内容 |
|---|---|
| 得意 | 要約、言い換え、構造化（箇条書き/JSON） |
| 得意 | 文章の“たたき台”作成 |
| 得意 | コードの小さな雛形生成（ただし検証は必須） |
| 苦手/危険 | 事実保証（自信満々に間違えることがある） |
| 苦手/危険 | 機密情報の入力（学習/ログ/漏洩リスク） |
| 苦手/危険 | 長文・大量データの一括処理（コスト・遅延・失敗） |

## 5.2 プロンプト設計の基本（最低限）

プロンプトは次の3点が揃うと安定します。

- 指示: 何をしてほしいか
- 入力: 対象データ
- 出力形式: どう返すか（JSON/表/箇条書き）

例（構造化出力）:

- 出力をJSONに固定する
- 必須キーを指定する
- 欠損時の扱い（空文字/`null`/"unknown"）を指定する

`JSON` は「キーと値の組」でデータを表す形式で、APIの入出力でよく使います。たとえば `{"summary": "..."}` のような形です。

実用的なプロンプトのパターン集は [【ChatGPT】個人的お気に入りプロンプトまとめ（Zenn）](https://zenn.dev/ryome/articles/c1f229822efb96) も参考になります。

## 5.3 API基礎とキー管理

### 5.3.1 HTTP基礎（API連携の前提）

APIとの通信は、HTTP という通信ルールで行うことが多いです。ここでは最低限の用語だけ押さえます。

API連携で最低限わかっていると強い用語:

| 用語 | 最低限の理解 |
|---|---|
| HTTPメソッド | `GET` は取得、`POST` は送信 |
| ステータスコード | 200 は成功、400 は入力不正、401 は認証、429 は回数制限、500 はサーバ側の問題 |

> [!NOTE]
> ステータスコードは「HTTP通信の結果番号」です。2xxは成功、4xxは「こちら側の問題」（キーが間違っている等）、5xxは「サーバ側の問題」です。401は「認証失敗（APIキーが違う）」、429は「呼びすぎ」と覚えると便利です

最初は次の切り分けだけできれば十分です。

- 401: キーや認証設定を見直す
- 429: 少し待つ。連打やループ呼び出しを疑う
- 500: 自分の入力だけでなく、相手側の障害も疑う

`JSON` は API でよく使うデータ形式です。

### 5.3.2 LLM APIの安全運用（キー管理中心）

APIキーは「そのAPIを使う権限があることを示す認証情報」です。パスワード同等で、漏洩は課金事故・情報漏洩に直結します。

> [!WARNING]
> APIキーが漏れると、第三者がそのキーでAPIを呼び出し、短時間で高額課金やデータ漏洩を起こすことがあります。誤って公開した場合は、そのキーを使い続けず、すぐに削除または再発行してください

学習到達（チェック）:

- APIキーが「パスワード同等」である理由を説明できる
- 環境変数/`.env` を使ってコード外に置ける
- `.gitignore`（Gitで追跡しないファイルを書く設定）で秘匿情報をコミットしない
- 公開前に漏洩チェックの手順を持てる

演習（推奨フロー）:

- `.env.example` を用意し、実キーは `.env` に置く
- うっかりログ出力をしない（例: printでキーを出さない）
- Gitの差分で秘匿情報が含まれていないか確認

運用ルール（最小）:

- APIキーは `.env` またはデプロイ先のSecretsに置く
- `.env` は絶対にコミットしない
- エラーやログにAPIキーを出さない
- 公開前に `git status`（Gitの状態確認コマンド）と差分を確認
- 具体的な対策は [APIキー漏洩を防ぐ5つの実践テクニック（Qiita）](https://qiita.com/myougaTheAxo-VT/items/ac0688dbfeda9a690ce8) が実践的

## 5.4 PythonからLLM APIを呼ぶ最小パターン（プロバイダ非依存）

プロバイダによってエンドポイントやリクエスト形式は違います。
この教材では「HTTPでJSONを投げてJSONを受け取る」形をまず身につけます。

### 5.4.1 環境変数の例

| 環境変数 | 役割 |
|---|---|
| `LLM_API_KEY` | APIキー |
| `LLM_API_BASE_URL` | ベースURL（例: `https://api.example.com`） |
| `LLM_MODEL` | モデル名（プロバイダの指定に従う） |

### 5.4.2 最小コード（雰囲気）

以下は**OpenAI互換のレスポンス形式を例にした最小パターン**です。
実際にはプロバイダごとにURLやJSONの形が違うため、「環境変数を読む → HTTPで送る → 失敗を検知する」という骨格を押さえてください。
`httpx` は、PythonからHTTP通信を行うためのライブラリです。

読む時は、次の順に分けると追いやすいです。

1) APIキーやURLを読む
2) 送るデータ (`payload`) を作る
3) 認証情報 (`headers`) を作る
4) `httpx.post(...)` で送る
5) `resp.json()` で返り値の形を見る

コードを読む時に一気に全部理解しようとせず、「設定を読む部分」「送信する部分」「返り値を確認する部分」に線を引くつもりで眺めると追いやすくなります。

```python
import os

import httpx
from dotenv import load_dotenv


load_dotenv()

api_key = os.environ.get("LLM_API_KEY")
base_url = os.environ.get("LLM_API_BASE_URL")
model = os.environ.get("LLM_MODEL")

if not api_key:
	raise RuntimeError("LLM_API_KEY is missing")
if not base_url:
	raise RuntimeError("LLM_API_BASE_URL is missing")

payload = {
	"model": model,
	"input": "要約して: ...",
}

headers = {
	"Authorization": f"Bearer {api_key}",
	"Content-Type": "application/json",
}

resp = httpx.post(f"{base_url}/chat", json=payload, headers=headers, timeout=30)
resp.raise_for_status()

data = resp.json()
print(data)
```

> [!NOTE]
> `load_dotenv()` は `.env` ファイルの中身を読み込んで、環境変数として使えるようにする関数です。`os.environ.get("LLM_API_KEY")` でその値を取得できます。これによりコードに直接APIキーを書かずに済みます

> [!NOTE]
> `httpx.post(...)` はHTTP POSTリクエストを送る関数です。`raise_for_status()` は「HTTPエラー（401や500など）が返ってきたら例外を発生させる」メソッドです。これがないとエラーに気づかずに処理が進んでしまいます

> [!NOTE]
> `Authorization: Bearer ...` は、APIキーをHTTPヘッダーに乗せて送る時によく使う標準的な書き方です。サーバ側はこのヘッダーを見て認証します

ポイント:

- “環境変数が無い”を最初にエラーにする（後で楽）
- `raise_for_status()` でHTTPエラーを落とす
- まずは `print(data)` で形を観察してから、必要なフィールドだけ取り出す

LLM APIとStreamlitを組み合わせたチャットアプリの実装例は [Streamlitで自分用ChatGPTを作る（Zenn）](https://zenn.dev/kentarok/articles/5c326b627c1b2c) を参考にしてください。

## 5.5 出力の品質を上げる（検証と評価）

LLMの出力は「それっぽく見えるが間違っている」ことがあります（ハルシネーション）。
**AIの出力を鵜呑みにせず検証する習慣**が、この教材で最も重要なスキルの1つです。

### 5.5.1 なぜ検証が必要か

- LLMは自信満々に嘘をつくことがある（存在しないURLや論文を生成する等）

> [!NOTE]
> これを「ハルシネーション（hallucination = 幻覚）」と呼びます。AIの出力は必ず「本当に合っているか？」を自分で確認する習慣が大切です

- 出力の"形式"は正しくても"内容"が間違っている場合がある
- 同じプロンプトでも結果が変わることがある（再現性が低い）

対策の基本姿勢:

- **構造（形式）は自動チェック**する（JSONパース、必須キーの確認）
- **内容（事実）は人間が確認**する（少なくとも最初の数件は目視）
- 自動チェックで弾ける範囲を広げておくと、目視の負担が減る

### 5.5.2 最小の検証コード

LLMに「JSON形式で返して」と頼んだ場合の検証パターン:

一度に全部読むと重いので、次の4段階だと思って追ってください。

1) JSONとして読めるか
2) 返り値の型が想定通りか
3) 必須キーがそろっているか
4) 値が空でないか

```python
import json


def validate_llm_output(raw_text: str, required_keys: list[str]) -> dict:
	"""LLM出力をJSONとしてパースし、必須キーを検証する"""
	# 1) JSONとしてパースできるか
	try:
		data = json.loads(raw_text)  # JSON文字列をPythonの辞書に変換
	except json.JSONDecodeError as e:
		raise ValueError(f"JSON parse error: {e}")

	# 2) 辞書か（リストや文字列が返ることもある）
	if not isinstance(data, dict):  # dict かどうかを確認
		raise ValueError(f"Expected dict, got {type(data).__name__}")

	# 3) 必須キーが存在するか
	missing = [k for k in required_keys if k not in data]
	if missing:
		raise ValueError(f"Missing keys: {missing}")

	# 4) 値が空でないか（最低限）
	empty = [k for k in required_keys if not data[k]]
	if empty:
		raise ValueError(f"Empty values for keys: {empty}")

	return data
```

使い方:

```python
# LLMから返ってきた生テキスト（ここはOpenAI互換レスポンスの例）
raw = resp.json()["choices"][0]["message"]["content"]

try:
	result = validate_llm_output(raw, required_keys=["summary", "keywords"])
	print("OK:", result)
except ValueError as e:
	print("NG:", e)
	# → リトライするか、エラーとして記録する
```

### 5.5.3 内容の検証（人間チェックの型）

形式チェックを通過しても「内容が正しいか」は別問題です。

最小の評価ワークフロー:

1) テスト入力を5件用意する（自分が正解を知っているもの）
2) LLMに処理させる
3) 出力と期待値を並べて目視で比較する
4) 「どう間違えたか」を記録する（プロンプト改善の材料になる）

評価軸（最小3つ）:

- 正確さ: 事実・数値が壊れていないか
- 網羅性: 必須項目が埋まっているか
- 形式: JSONが壊れていないか（パースできるか）

最小のチェック（例）:

- JSONとしてパースできる
- 必須キーが存在する
- 文字数が上限以内

## 演習

### 演習1: 検証コードを試す（APIキー不要）

5.5.2 の `validate_llm_output` 関数を `src/validate.py` にコピーし、以下のテストコードを末尾に追加して実行してみましょう:

```python
# テスト用（LLMが返したと仮定するテキスト）
test_ok = '{"summary": "Pythonは汎用言語です", "keywords": ["Python", "言語"]}'
test_broken = '{"summary": "Pythonは汎用言語です"}'
test_not_json = 'これはJSONではありません'

for label, text in [("正常", test_ok), ("キー不足", test_broken), ("非JSON", test_not_json)]:
    try:
        result = validate_llm_output(text, required_keys=["summary", "keywords"])
        print(f"{label}: OK → {result}")
    except ValueError as e:
        print(f"{label}: NG → {e}")
```

```bash
python src/validate.py
```

「正常」だけ OK になり、他は NG（エラー理由つき）で表示されれば成功です。

### 演習2: プロンプトの比較（APIキーがある場合）

- 同じ課題を複数プロンプトで比較する
- 出力形式（JSON/箇条書き）の指定を試す

（任意）“壊れたJSON”対策の考え方:

- まずはプロンプトでJSON固定
- それでも壊れるなら、再試行（リトライ）や“修復用プロンプト”を検討
## 学習ロードマップ（LLM APIによるアプリケーション構築）

この章で扱った内容を振り返るためのチェックリストです。

- APIの基礎を学ぶ
- 生成AIのAPIを利用したアプリの事例を知る
- 生成AIのAPIを利用する準備を整える
- Pythonの開発環境を整える
- 簡単なAPI連携を体験する
- 機能を拡張して簡単なチャットアプリを作る #1
- 機能を拡張して簡単なチャットアプリを作る #2
- APIを利用する際の注意点を学ぶ
- これまでに学んだことを振り返る
## 課題（任意）

- プロンプト改善ログ（before/afterと観察）を作る
- 秘匿情報の運用ルール（短いチェックリスト）を作る

## 参考文献

- [Zenn - ChatGPTはどのように学習を行なっているのか](https://zenn.dev/ttya16/articles/chatgpt20221205) — LLMの学習の仕組みを分かりやすく解説
- [Zenn - 【ChatGPT】個人的お気に入りプロンプトまとめ](https://zenn.dev/ryome/articles/c1f229822efb96) — 実用的なプロンプト設計のパターン集
- [Zenn - LangChain アプリケーション開発入門 - Streamlit 活用ガイド](https://zenn.dev/cloud_ace/articles/langchain-beginner-streamlit) — LLM APIをStreamlitから利用する実装例
- [Qiita - APIキー漏洩を防ぐ5つの実践テクニック](https://qiita.com/myougaTheAxo-VT/items/ac0688dbfeda9a690ce8) — APIキー管理のベストプラクティス
- [Zenn - Streamlitで自分用ChatGPTを作る](https://zenn.dev/kentarok/articles/5e326b627c1b2c) — LLM APIとStreamlitを組み合わせた最小チャットアプリの実装
