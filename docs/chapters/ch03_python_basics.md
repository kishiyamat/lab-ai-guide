# 第3章 Python基礎概説

## 目的

この章のゴールは「Pythonで最小の処理を書けて、uv（Pythonの依存関係と実行環境を管理する道具）で再現できる」状態にすることです。

| 段階 | 到達基準（できること） | 観察ポイント（例） |
|---|---|---|
| 1 | 変数/型/リスト/辞書と、`if`/`for`の基本で短い処理を書ける | 例: 辞書の`items()`で集計結果を表示できる |
| 2 | 関数分割（parse/transform/output）と例外処理で“落ち方”を制御できる | 入力が壊れてもクラッシュせずメッセージを出せる |
| 3 | `uv init/venv/add/sync`で環境を再現し、最小テスト（`assert`）で仕様を固定できる | `pyproject.toml`/`uv.lock`がある前提で再実行できる |

## 本章の前提条件

- 第2章までの環境が動いている（VS Code + ターミナル）
- “完璧に暗記”ではなく、**よく使う型** を身につける
- 迷ったら次の順で確認: `pwd` → 実行コマンド → エラー末尾5行

## 到達目標（チェック）

- 基本型（文字列/数値/真偽/None）とリスト/辞書を使ってデータを表現できる
- if/for/while を使い分けて処理を分岐・反復できる
- ファイルを読み書きし、文字列操作（split/join/strip/f-string）でテキストを加工できる
- `import` で標準ライブラリや外部パッケージを使える
- 関数で処理を分け、入力と出力の流れを整理できる
- クラスと例外処理の役割を説明し、必要な場面で使える
- `uv init` / `uv venv` / `uv add` / `uv sync` で再現可能な環境を作り、`.venv` をGitに入れない運用が分かる

この章では、`uv` を「Pythonプロジェクトの設定・依存ライブラリ・実行環境をまとめて管理する道具」として使います。

## 3.1 Python概観と実行環境

- Pythonの概要を理解する
- Pythonの開発環境を構築する
- Pythonの基本的な書き方を理解する
- パッケージ・モジュールを理解する

補足:

- Pythonは「インデント（字下げ）」でブロックを表します（ここでつまずきがち）
- `if` や `for` の次の行は、半角スペース4つぶん下げて書くのが基本です
- ファイル実行の基本は `python src/main.py`
- まずは `print()` で途中の値を観察できるようにする
- モダンなPython開発環境（uv / Ruff / Pyright等）の全体像は [AIエンジニアリング入門：Pythonによる開発の基礎（Zenn）](https://zenn.dev/dalab/articles/61f06f6b516f4e) も参考になる

### 3.1.1 uv（依存関係と実行環境の再現）

- uvで仮想環境を作る（`uv venv`）
- プロジェクトを初期化する（`uv init`）
- 依存関係を追加する（`uv add`）
- 依存関係を揃える（`uv sync`）
- `.venv` をGitに入れない運用を確認する

ここで出てくる主なファイルとフォルダを先に整理します。

- `pyproject.toml`: Pythonプロジェクトの設定や依存ライブラリを書くファイル
- `uv.lock`: 依存ライブラリのバージョンを固定するファイル
- `.venv/`: そのプロジェクト専用のPython環境（仮想環境）

要点（最小手順、macOS / WSL / Linux 共通）:

- まず確認: `python3 --version` または `python --version` を実行し、3.10 以上が出ればそのまま進めて大丈夫です
- Python を用意: `uv python install 3.12`（`command not found` が出る、または古すぎる場合に実行）
- プロジェクト作成: `mkdir my-app && cd my-app`
- `pyproject.toml` 作成: `uv init`（初回のみ）
- 仮想環境: `uv venv .venv`
- 依存追加: `uv add python-dotenv httpx`
- 依存再現: `uv sync`

生成される/管理するもの:

- コミットする: `pyproject.toml` / `uv.lock`（再現性のため）
- コミットしない: `.venv/`（第2章で扱った `.gitignore` に書いて、変更履歴の対象から外す）

典型的な詰まりポイント:

- `uv add` が失敗する → まず `uv init` 済みか確認
- `python` の実行が違う → `.venv` を使っているか（VS CodeのPython選択も確認）
- "動くのに他人が動かない" → `uv.lock` がコミットされているか確認

uvの詳しいコマンド体系は [uv（pythonパッケージマネージャー）の使い方 詳細版（Zenn）](https://zenn.dev/tabayashi/articles/52389e0d6c353a) を参照してください。

**ハンズオン: uvでプロジェクトを作る**

以下を**ターミナルで1行ずつ実行**して、uvプロジェクトの作成から実行までを体験します。

```bash
# 1. プロジェクトを作る
mkdir my-app && cd my-app
uv init
```

`uv init` を実行すると以下が自動生成されます:

- `pyproject.toml` — プロジェクト名・Pythonバージョン・依存を管理するファイル
- `main.py` — サンプルコード（`def main(): print("Hello from my-app!")` のような関数が入っている）
- `README.md`

```bash
# 2. 自動生成されたファイルを確認
cat pyproject.toml
cat main.py
```

```bash
# 3. 依存パッケージを追加する（例: python-dotenv）
uv add python-dotenv
```

`uv add` を実行すると `.venv/`（仮想環境）と `uv.lock` が自動で作られます。

```bash
# 4. uv run でスクリプトを実行する
uv run python main.py
```

`Hello from my-app!` と表示されれば成功です（プロジェクト名部分は実際の名前になります）。

> **ポイント**: `uv run python ...` は「このプロジェクトの仮想環境でPythonを実行する」コマンドです。`uv run` を付けることで `.venv` の中のパッケージが使えます。
> 迷ったら、まず `uv run` 付きで実行してください。`uv` を使っている章では、それが最も安全です。

もし `uv run python main.py` が動いたのに `python main.py` では失敗するなら、使っているPythonが違う可能性があります。まずは `uv run` 付きで統一してください。

```bash
# 5. .venv はGitにコミットしない
echo '.venv/' >> .gitignore
```

ここでの `.gitignore` は、第2章で説明した「Gitで追跡しないファイルを書く設定ファイル」です。

## 3.2 データ型と制御構文

### 3.2.1 データの扱い方（基礎）

- データの扱い方を理解する
- 変数を理解する
- 変数を使って四則演算する
- 配列（リスト・タプル・セット）を理解する
- 連想配列（ディクショナリ）を理解する
- リスト/ディクショナリを使いこなす

よく使う型: `int`（整数）/ `float`（小数）/ `str`（文字列）/ `bool`（真偽）/ `None`

型ヒント（例: `list[str]`）は、「この変数にどんな値が入る予定か」を人間やエディタに伝えるメモです。書かなくてもPythonは動きますが、補完やエラー発見に役立ちます。

型の確認:

```python
x = 3.14
print(type(x))
```

文字列は「見た目が数字でも文字列」のことがあります。

```python
n = "10"
print(n + "5")  # "105"
print(int(n) + 5)  # 15
```

リストと辞書:

- リスト: "順番のある箱"
- 辞書: "名前で取り出せる箱"

```python
names = ["A", "B", "C"]
print(names[0])

user = {"name": "Alice", "age": 20}
print(user["name"])
```

### 3.2.2 制御構文（条件分岐・繰り返し）

- 条件分岐のif文を理解する
- 条件分岐のif文で処理を切り替える
- 繰り返し処理のfor文を理解する
- 繰り返し処理のwhile文を理解する
- 配列や辞書の繰り返し処理を理解する
- 繰り返し処理を使いこなす

条件分岐の例:

```python
score = 72
if score >= 80:
	result = "A"
elif score >= 60:
	result = "B"
else:
	result = "C"
print(result)
```

繰り返しの例:

```python
total = 0
for x in [1, 2, 3]:
	total += x
print(total)
```

辞書の繰り返し（頻出）:

> [!NOTE]
> `.items()` は辞書の「キーと値のペア」を順番に取り出すメソッドです。`k, v` はそれぞれキーと値を受け取る変数です。以下の例では「"a", 2」と「"b", 1」が順番に出力されます

まず中身を見ると、何が起きているか分かりやすいです。

```python
counts = {"a": 2, "b": 1}
print(list(counts.items()))  # [('a', 2), ('b', 1)]
```

この「2個組」を `k, v` に分けて受け取っています。

```python
counts = {"a": 2, "b": 1}
for k, v in counts.items():
	print(k, v)
```

## 3.3 ファイル操作と文字列

### 3.3.1 ファイルの読み書き

Pythonでファイルを扱う最小パターンは `with open(...)` です。

読み込み:

> [!NOTE]
> `with open(...) as f:` は「ファイルを開いて、ブロックが終わったら自動で閉じる」書き方です。`as f` の `f` はファイルを操作するための変数です

```python
with open("data/input.txt", encoding="utf-8") as f:
	text = f.read()
print(text)
```

1行ずつ読む（大きいファイル向き）:

```python
with open("data/input.txt", encoding="utf-8") as f:
	for line in f:
		print(line.strip())
```

書き込み:

```python
with open("data/output.txt", "w", encoding="utf-8") as f:
	f.write("1行目\n")
	f.write("2行目\n")
```

ポイント:

- `with` を使うとファイルの閉じ忘れを防げる
- `encoding="utf-8"` を明示すると文字化けしにくい
- 読み込みモード（デフォルト）と書き込みモード（`"w"`）を区別する

### 3.3.2 文字列操作（よく使うメソッド）

テキスト処理は文字列メソッドの組み合わせが基本です。

```python
s = "  Hello, World!  "
s.strip()          # "Hello, World!"（前後の空白除去）
s.lower()          # "  hello, world!  "
s.split(",")       # ['  Hello', ' World!  ']
"→".join(["A","B"])  # "A→B"
s.replace("World", "Python")  # "  Hello, Python!  "
s.startswith("  He")  # True
```

f-string（文字列埋め込み）:

```python
name = "Alice"
score = 85
print(f"{name}のスコアは{score}点です")
```

CSVを簡易的に扱う例:

```python
with open("data/input.csv", encoding="utf-8") as f:
	for line in f:
		cols = line.strip().split(",")
		print(cols)
```

### 3.3.3 import（モジュールの利用）

Pythonは標準ライブラリや外部パッケージを `import` で読み込みます。

```python
import os                          # モジュール全体を読み込む
from pathlib import Path           # モジュールから特定の名前だけ読み込む
import json                        # JSON処理（API連携で頻出）
```

よく使う標準ライブラリ:

- `os` : 環境変数、ファイルパス操作
- `json` : JSONの読み書き（API連携の基本）
- `pathlib` : ファイルパスの操作（`os.path` より読みやすい）
- `re` : 正規表現（テキスト前処理で使う）

`uv add` で追加したパッケージも同じ `import` で使えます。

## 3.4 関数

### 3.4.1 関数と設計の入口

- 関数を理解する
- 関数の引数・戻り値を理解する
- 関数を使いこなす
- 変数のスコープを理解する
- 変数スコープを正しく使う

"長いスクリプト"になったら、次の3分割が効きます。

- `parse`（入力を読む）
- `transform`（加工する）
- `output`（出力する）

いきなり長い式にせず、まずは「1個ずつ変換する」形から始めると読みやすくなります。

```python
words = ["  A", "B  ", "   "]
cleaned = [word.strip() for word in words]
print(cleaned)  # ['A', 'B', '']
```

この形に慣れてから、「空文字を除外する条件」を後ろに足します。

最初は for ループで書いてから、あとで1行に縮めても構いません。

```python
result = []
for line in lines:
	cleaned = line.strip()
	if cleaned:
		result.append(cleaned)
```

「まず動く形で書く → そのあと短くする」の順で進める方が、初心者には安全です。

```python
def transform(lines: list[str]) -> list[str]:
	return [line.strip() for line in lines if line.strip()]
```

> [!NOTE]
> `lines: list[str]` は「linesは文字列のリスト」という型ヒント（型の注釈）です。`-> list[str]` は「戻り値も文字列のリスト」という意味です。書かなくても動きますが、読み手への情報として役立ちます

> [!NOTE]
> `[line.strip() for line in lines if line.strip()]` は「リスト内包表記」という書き方です。forループで書くと以下と同じ意味です:
> ```python
> result = []
> for line in lines:
>     if line.strip():  # 空白だけの行を除外
>         result.append(line.strip())
> ```

## 3.5 クラスとエラー対応

### 3.5.1 クラス・日付時刻

- クラスを理解する
- クラスを使いこなす
- 日付・時刻の処理を理解する

この教材のMVPでは「関数 + 辞書」で十分なことが多いです。
クラスは"データと処理をまとめたい"場面で導入します。

> [!NOTE]
> `self` は「そのオブジェクト自身」を指す変数です。`__init__` はオブジェクトを作る時に自動で呼ばれる特殊なメソッド（初期化）です。例: `user = User("Alice", 20)` と書くと、nameが"Alice"、ageが20のUserが作られます

```python
class User:
	def __init__(self, name: str, age: int) -> None:
		self.name = name
		self.age = age

	def is_adult(self) -> bool:
		return self.age >= 18
```

### 3.5.2 例外処理と生成AI活用

- エラーハンドリングの方法を理解する
- 生成AIによるエラーの対処方法を理解する
- 生成AIでテストケースを作る
- 生成AIによるコードレビューの方法を理解する

例外処理: 失敗しうる処理（ファイル、ネットワーク、API）は `try/except` で囲います。

> [!NOTE]
> `int("abc")` は文字列"abc"を整数に変換しようとして失敗します。`try` ブロック内でエラーが起きると、プログラムが止まらずに `except` ブロックに移ります

```python
try:
	x = int("abc")
except ValueError:
	x = 0
print(x)
```

### 3.5.3 デコレータ（後続章で出てくる記法）

第4章や第8章では `@st.cache_data` や `@dataclass` のように、行頭に `@` が付く記法が出てきます。
これは**デコレータ**と呼ばれ、「関数やクラスに追加のふるまいを与える仕組み」です。

最初は「関数の直前に置く特別な目印」くらいに理解しておけば十分です。

```python
def greet(name: str) -> str:
	return f"Hello, {name}!"
```

後続章では、次のように「キャッシュする」「データ用クラスとして扱う」といった目的で使います。

```python
@some_decorator
def greet(name: str) -> str:
	return f"Hello, {name}!"
```

テストとデバッグの最小:

- デバッグは「観察点（print）を増やす」→「小さく再現する」→「原因を1つに絞る」
- テストは"仕様を固定する"ためのメモ。最初は `assert` で十分です

`assert 条件` は「その条件が成り立たなければエラーにする」という書き方で、簡単な動作確認に向いています。

```python
def add(a: int, b: int) -> int:
	return a + b

assert add(1, 2) == 3
```

## 演習課題

### 演習1: TSVの簡単な整形

`data/input.tsv` を手で作ります（VS Codeで新しいファイルを作成し、タブ区切りで3行ほど書く）:

```
名前	スコア	コメント
Alice	85	良い
Bob	72	もう少し
```

※ 各列の間はTabキーで区切ります（スペースではありません）。

次に `src/main.py` を作り、以下のように読み込み → 整形 → 出力してみましょう:

```python
with open("data/input.tsv", encoding="utf-8") as f:
    for line in f:
        cols = line.strip().split("\t")
        print(cols)
```

実行:

```bash
python src/main.py
```

`['名前', 'スコア', 'コメント']` のようにリストとして表示されれば成功です。

### 演習2: 関数分割（parse / transform / output）

演習1のコードを3つの関数に分割してみましょう:

```python
def parse(path: str) -> list[list[str]]:
    """ファイルを読み、行ごとにリストへ分割する"""
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            cols = line.strip().split("\t")
            rows.append(cols)
    return rows

def transform(rows: list[list[str]]) -> list[list[str]]:
    """ヘッダー行を除き、空行を取り除く"""
    return [row for row in rows[1:] if row != [""]]

def output(rows: list[list[str]]) -> None:
    """整形して表示する"""
    for row in rows:
        print(" | ".join(row))

data = parse("data/input.tsv")
data = transform(data)
output(data)
```

### 演習3: 例外処理（入力が壊れている時の扱い）

入力ファイルが存在しない場合を `try/except` で処理してみましょう:

```python
try:
    data = parse("data/missing.tsv")
except FileNotFoundError:
    print("エラー: ファイルが見つかりません")
    data = []
```

## 課題（任意）

- 小さなデータ整形ツール（CLI想定）を作る
- 再現手順（uvで環境を作る手順）をdocsに書く

## 参考文献

- [Zenn - uvだけでPythonプロジェクトを管理する](https://zenn.dev/turing_motors/articles/594fbef42a36ee) — uvを使ったプロジェクト管理の実践ガイド
- [Zenn - uv（pythonパッケージマネージャー）の使い方 詳細版](https://zenn.dev/tabayashi/articles/52389e0d6c353a) — uvのコマンド体系を詳しく解説した記事
- [Zenn - AIエンジニアリング入門：Pythonによる開発の基礎（uv, Ruff, dataclass, Pyright, Git hooks）](https://zenn.dev/dalab/articles/61f06f6b516f4e) — モダンなPython開発環境の全体像
- [Zenn - uvで学ぶPythonの基礎](https://zenn.dev/robon/articles/9ff1b7380dd22b) — uvをベースにしたPython学習の手引き
- [Zenn - Pythonの仮想開発環境「uv」のキホン](https://zenn.dev/hrk_sgyumm23/articles/1980f67661758c) — uv venvの基本的な使い方まとめ
