# 第8章 AIアプリケーション設計

## 目的

この章のゴールは「AIアプリを“運用できる形”に整える（壊れにくい・高くなりすぎない・再現できる）」ことです。

| 段階 | 到達基準（できること） | 観察ポイント（例） |
|---|---|---|
| 1 | 入出力（成功/失敗）を固定し、基本的なエラー処理方針を決められる | 入力上限、タイムアウト、401/429の扱いが書ける |
| 2 | キャッシュ/ログ/コスト上限の方針を決め、再現性のための記録項目を挙げられる | モデル名、プロンプト版、所要時間などを残す設計になっている |
| 3 | UIと中身を分離した最小構成を作り、評価（少数例）で改善の比較ができる | `run_pipeline()`のI/Oが固定され、before/afterが比較できる |

## 本章の前提条件

- 目的は“綺麗な設計”より、研究室で回る **実装の型** を作ること
- LLMは不確実、外部APIは落ちる、クラウドは環境が違う —— を前提にします

## 到達目標（チェック）

- 入出力をJSON等で明確化できる
- キャッシュの目的（コスト/速度）を説明できる
- 非同期処理が必要なケースを説明できる
- APIコスト管理（制限/回数/ログ）ができる

この章では、`I/O` は Input/Output（入出力）、`timeout` は「何秒待って諦めるか」の設定、`ログ` は実行記録、`キャッシュ` は計算済み結果の再利用、`非同期` は待ち時間の間に別の処理を進める考え方として使います。

## 8.1 入出力と例外設計

### 8.1.1 入出力設計（契約の定義）

AIアプリは、入出力が曖昧だと改善できません。
ここでいう `I/O`（Input/Output）は、「何を受け取り、何を返すか」という約束ごとのことです。

最小のI/O契約（例）:

```json
{
	"input": {
		"text": "必須。最大文字数 N"
	},
	"output": {
		"result": "必須",
		"warnings": []
	},
	"error": {
		"error_code": "失敗時のみ返す",
		"message": "失敗内容を短く説明する"
	}
}
```

JSONで固定するメリット:

1) ログに残しやすい
2) 後から評価・再実行しやすい
3) UI（Streamlit）と分離しやすい

### 8.1.2 失敗時設計（例外処理方針）

"落ちる"のは避けられません。落ち方を設計します。

| 失敗種別 | 基本方針 |
|---|---|
| 入力エラー | 空 / 長すぎ / 形式違いは UI で弾く |
| 外部APIエラー | 401 / 429 / 500 に対して、リトライ・待機・中止のどれを取るか決める |
| タイムアウト | API が返ってこない時に「30秒で諦める」のような上限を設ける |

Streamlit側の基本:

1) 例外は握りつぶさず、ユーザに短いメッセージを出す
2) 詳細はログに残す（キーや個人情報は残さない）

## 8.2 パフォーマンスとコスト管理

### 8.2.1 キャッシュ設計（コスト／速度）

キャッシュは「一度計算した結果を保存して再利用する仕組み」です。目的は主に2つです。

- 同じ入力に対して同じ結果を再利用してコストを下げる
- 重い前処理（モデルロード等）を使い回して速度を上げる

最小の決め方:

- 何をキャッシュする？（結果/中間データ/モデル）
- いつ無効化する？（期限/モデル更新/コード更新）
- どこに置く？（メモリ/ファイル/外部ストレージ）

### 8.2.2 非同期／並列処理（必要時）

非同期処理は、ネットワーク待ちのような時間が長い処理で「待っている間に別の仕事を進める」考え方です。

必要になる場面:

- 複数のAPI呼び出しをまとめて行う
- ファイル処理やネットワーク待ちが長い

最初は"同期"で作り、遅くなってから検討で十分です。

### 8.2.3 コスト管理（LLM/API）

最低限やること:

- 上限を設ける（入力文字数、最大呼び出し回数）
- ログに"回数/時間/失敗"を残す（秘密は残さない）
- 高コスト処理はボタンで明示的に実行させる（自動実行しない）

LLM APIのコスト最適化の実例は [OpenAIの蒸留機能(Model Distillation)を使って運用中のLLMのコストを削減する取り組み（Zenn）](https://zenn.dev/pharmax/articles/f4ae12a91cca45) を参照してください。

## 8.3 ログと評価

### 8.3.1 ログおよび観測（再現性の確保）

ここでのログは、入力・出力・エラー・所要時間などの実行記録を残すことを指します。

ログの目的は「後で原因を再現できるようにすること」であって、何でも保存することではありません。特に秘密情報は、そのまま残さない方針を先に決めます。

最低限残すと強いログ:

| ログ項目 | 何のために残すか |
|---|---|
| 入力のメタ情報（文字数、言語、ハッシュ等） | 同じ種類の入力を後で集計できるようにする |
| プロンプトのバージョン（全文は機密に注意） | どの指示で結果が変わったか比較できるようにする |
| モデル名 / パラメータ（温度など） | 実行条件の違いを追えるようにする |
| 成功 / 失敗、エラー種別、所要時間 | 問題の発生条件や遅さを再現できるようにする |

`ハッシュ` は、元の文章を直接残さずに同一性だけを確認するための短い識別子です。秘密情報をそのまま保存したくない時に使います。

たとえば「同じ問い合わせ文が何回失敗しているか」だけを追いたい時、本文そのものではなく本文から作ったハッシュ値をログに残すと、内容を保存せずに件数だけ集計できます。

### 8.3.2 最小評価（「動作」以上を検証する）

1) 期待する出力を5〜10例だけ集める
2) 評価軸を決める（必須項目、形式、誤りの種類）
3) before/after で改善を比較する

LLMの場合の最小チェック:

- JSONが壊れていない
- 必須キーが埋まっている
- 禁止事項（個人情報など）を出していない

## 8.4 最小実装構成（UIと処理の分離）

Streamlitの`app.py`に全部書き始めると、評価・テスト・再利用が難しくなります。
最小でも「UI」と「中身」を分けると運用が楽になります。

例（イメージ）:

| ファイル | 役割 |
|---|---|
| `src/core.py` | 入力検証、LLM呼び出し、後処理（純Pythonで動く） |
| `app.py` | Streamlit UI（ボタン、表示、例外表示） |

最小の“中身”の形（疑似コード）:

```python
from dataclasses import dataclass


@dataclass
class AppConfig:
	model: str
	api_base_url: str | None
	timeout_s: float
	max_input_chars: int
```

> [!NOTE]
> `@dataclass` は「データをまとめるクラスを簡単に作る」仕組みです。通常のクラスでは `__init__` を自分で書きますが、`@dataclass` を付けると自動で作られます。`str | None` は「文字列またはNone」という型を表します。`@...` の記法自体は、第3章 3.5.3 のデコレータと同じ考え方です

```python
def validate_input(text: str, *, max_chars: int) -> str:
	text = (text or "").strip()
	if not text:
		raise ValueError("empty input")
	if len(text) > max_chars:
		raise ValueError("input too long")
	return text


def run_pipeline(text: str, *, config: AppConfig) -> dict:
	text = validate_input(text, max_chars=config.max_input_chars)
	# ここで: キャッシュ参照 → LLM呼び出し → JSON整形 → 返却
	return {"result": "...", "warnings": []}
```

ポイント:

- `run_pipeline()`は「入力 → 出力(dict)」の関数として固定する
- UI都合（Widget、セッション状態）を`core.py`に持ち込まない

最初は `app.py` だけでも構いませんが、入力検証やAPI呼び出しが20〜30行を超え始めたら `core.py` に切り出すと、テストと再利用がかなり楽になります。

保守性の高いPythonプロジェクト構成の全体像は [モダンなPython開発環境の技術スタック（Zenn）](https://zenn.dev/u_hyszk/articles/4df36535261b3d) が参考になります。UIと処理の分離や状態管理については [Streamlit in Snowflakeの設計で意識すると良さそうなポイント（Zenn）](https://zenn.dev/datum_studio/articles/ba80a63100db4e) も実践的です。

## 8.5 エンドツーエンドの最小例（全体像）

ここまでの章で学んだ要素を繋いだ最小のAIアプリの全体像を示します。
流れは次の4段階です。

1) 設定を読む
2) 入力を検証する
3) APIを呼ぶ
4) 出力を検証してUIに返す

`src/core.py`（処理本体 — UIに依存しない）:

```python
import json
import os

import httpx
from dotenv import load_dotenv


load_dotenv()


def call_llm(text: str) -> dict:
	"""テキストをLLMに送り、検証済みの結果を返す"""
	api_key = os.environ.get("LLM_API_KEY")
	base_url = os.environ.get("LLM_API_BASE_URL")
	model = os.environ.get("LLM_MODEL")

	if not api_key or not base_url:
		raise RuntimeError("API key or base URL is missing")

	# 入力検証
	text = text.strip()
	if not text:
		raise ValueError("入力が空です")
	if len(text) > 2000:
		raise ValueError("入力が長すぎます（2000文字以内）")

	# API呼び出し
	headers = {
		"Authorization": f"Bearer {api_key}",
		"Content-Type": "application/json",
	}
	payload = {"model": model, "input": text}
	resp = httpx.post(
		f"{base_url}/chat", json=payload, headers=headers, timeout=30,
	)
	resp.raise_for_status()
	raw = resp.json()

	# 出力検証（第5章の検証パターン、ここではOpenAI互換レスポンスを例にする）
	content = raw.get("choices", [{}])[0].get("message", {}).get("content", "")
	try:
		result = json.loads(content)
	except json.JSONDecodeError:
		raise ValueError("LLMの出力がJSONとして解析できません")

	if "summary" not in result:
		raise ValueError("LLM出力に必須キー 'summary' がありません")

	return result
```

`app.py`（Streamlit UI — 表示とエラーハンドリング）:

```python
import streamlit as st

from src.core import call_llm

st.title("テキスト要約アプリ")

text = st.text_area("テキストを入力してください")

if st.button("要約する"):
	if not text.strip():
		st.error("入力が空です")
	else:
		try:
			with st.spinner("処理中..."):
				result = call_llm(text)

			st.success("完了")
			st.json(result)
		except ValueError as e:
			st.error(f"入力または出力のエラー: {e}")
		except Exception as e:
			st.error(f"APIエラー: {e}")
```

> [!NOTE]
> `from src.core import call_llm` は「`src/core.py` ファイルから `call_llm` 関数を読み込む」という意味です。このようにファイルを分けることで、UIのコードと処理のコードを独立して管理できます

> [!NOTE]
> `with st.spinner("...")` は「処理中にユーザーに『処理中...』と表示する」機能です。`with` ブロックの中の処理が終わると自動的に表示が消えます

この例が示しているポイント:

- **UI（app.py）と処理（core.py）が分離**されている（第8章 8.4）
- **入力検証**が処理側にある（空/長すぎ → ValueError）
- **API呼び出し**のパターンが第5章と同じ（httpx + 環境変数）
- **出力検証**で LLM の返すJSONを検証している（第5章 5.5）
- **エラーハンドリング**でユーザにメッセージを出している（第8章 8.1）

### 8.5.1 典型的な詰まり要因

- `429 Too Many Requests`: バーストしすぎ。待つ/回数制限/キャッシュを入れる
- `401 Unauthorized`: Secrets未設定/環境変数名違い。Community CloudのSecretsとローカル`.env`を見直す
- 出力がJSONにならない: 期待フォーマットを明示し、壊れた時のフォールバック（再試行/エラー）を用意する
- ログに機密が混ざる: APIキー、個人情報、全文プロンプトの扱いを決める（ハッシュ/メタ情報中心にする）
- 再現できない: モデル名/温度/プロンプト版/コード版が記録されていない

## 演習課題

### 演習1: 設計メモを書く

`docs/design.md` を作成し、以下のテンプレートを埋めてみましょう（自分のアプリのアイデアで）:

```markdown
# アプリ設計メモ

## I/O
- 入力: テキスト（最大2000文字）
- 出力: JSON（`summary`, `keywords`）
- エラー: `{"error_code": "EMPTY_INPUT", "message": "..."}`

## Secrets
- ローカル: `.env` に `LLM_API_KEY` を設定
- デプロイ: Community Cloud の Secrets に設定

## キャッシュ
- 対象: LLMの応答（同一入力に対して）
- 期限: 1時間
- 置き場所: Streamlit `st.cache_data`

## コスト
- 上限: 1日100リクエストまで
- ログ: リクエスト回数、レスポンス時間、成功/失敗

## 失敗時の対応
- 401 → APIキー設定を確認するようメッセージ表示
- 429 → 「しばらく待ってください」と表示
- JSONパース失敗 → 「出力の解析に失敗しました」と表示
```

### 演習2: 8.5のコード構造を読み解く

8.5 のエンドツーエンド例を読み、以下の質問に答えてみましょう（実行は不要です）:

- `core.py` の `call_llm()` はどこで入力を検証していますか？
- API呼び出しが失敗した場合、`app.py` のどの `except` が受け止めますか？
- LLMの出力が JSON でなかった場合、何が起きますか？
- コスト: 上限/ログ
- 失敗: 代表エラーと対応

## 課題（任意）

- 設計メモ（I/O、キャッシュ、コスト）を作る

## 参考文献

- [Zenn - 社内向けStreamlitのデプロイの現実解](https://zenn.dev/dataheroes/articles/2eae5a5ad92534) — 運用を見据えたStreamlitアプリの設計・デプロイの知見
- [Zenn - Anthropicで利用されているモダンなPython開発のベストプラクティス](https://zenn.dev/yareyare/articles/d67aa75b37537c) — プロジェクト構成・テスト・CI/CDの実践的パターン
- [Zenn - OpenAIの蒸留機能(Model Distillation)を使って運用中のLLMのコストを削減する取り組み](https://zenn.dev/pharmax/articles/f4ae12a91cca45) — LLM APIのコスト管理と最適化の実例
- [Zenn - モダンなPython開発環境の技術スタック【uv / Ruff / ty / Taskfile etc.】](https://zenn.dev/u_hyszk/articles/4df36535261b3d) — 保守性の高いPythonプロジェクト構成の全体像
- [Zenn - Streamlit in Snowflakeの設計で意識すると良さそうなポイント](https://zenn.dev/datum_studio/articles/ba80a63100db4e) — UIと処理の分離、状態管理、パフォーマンスの設計指針

