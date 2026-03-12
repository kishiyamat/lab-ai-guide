# 第6章 データ分析および機械学習（API利用との比較）

## 目的

この章のゴールは「API利用と機械学習（自前学習）の違いを理解し、最小の分析→学習→評価を回せる」ことです。

| 段階 | 到達基準（できること） | 観察ポイント（例） |
|---|---|---|
| 1 | API利用と機械学習の違いを1分で説明でき、pandas（表形式データを扱うライブラリ）で読み込み/要約ができる | `head/info/describe/isna`で状態を見て言語化できる |
| 2 | train/test分割（学習用と評価用にデータを分けること）の意味を説明し、scikit-learn（機械学習ライブラリ）で最小の学習と評価を実行できる | 指標（例: accuracy）を出して解釈できる |
| 3 | リーク（漏洩）を避ける観点を持ち、再現可能な手順（前処理→学習→評価）を整理できる | 「全体で正規化してから分割」等のNG例を説明できる |

## 本章の前提条件

- 目的は“数学の証明”ではなく、研究室のデータを **再現可能に分析/学習** すること
- まずは小さなデータで「前処理→学習→評価」の筋道を体験します

## 到達目標（チェック）

- API利用: 既存モデルを呼ぶ、が説明できる
- 機械学習: データでモデルを作る、が説明できる
- pandasで集計・可視化ができる

この章では、機械学習の慣例に合わせて `X` を入力データ、`y` を予測したい値として書きます。
最初は記号に見えても、「入力」と「答え」を分けているだけです。

## 6.1 API利用と機械学習の差異（実務的観点）

| 観点 | API利用 | 機械学習（自分で学習） |
|---|---|---|
| 何を使うか | 既に作られたモデルを呼ぶ | データを集め、前処理し、学習して評価する |
| 準備 | データ準備は比較的軽いことが多い（ただし入力設計は重要） | データ作成、ラベル付け、評価設計まで自分で考える |
| コストの乗り方 | 呼び出し回数 / トークン / 従量に乗りやすい | データ作成・ラベル付け・評価設計に乗る |
| 改善の仕方 | 呼び出し方やプロンプトを調整する | 良いパイプラインができると、同じ枠組みで改善できる |

## 6.2 データ分析の最小手順（pandas）

pandas は、表形式のデータを Python で扱いやすくするライブラリです。CSVを読み、列ごとに集計し、欠損や型を確認する時に便利です。

最初の一歩はこの5つです。

1) 読む: `read_csv`
2) 見る: `head` / `info` / `describe`
3) 欠損を見る: `isna().sum()`
4) 集計する: `value_counts` / `groupby`
5) 描く: `plot`（まずは折れ線/棒/散布図）

### 6.2.1 サンプルデータの準備

この章の例で使う `data/sample.csv` を自分で作ります。VS Codeで `data/sample.csv` を新規作成し、以下を貼り付けて保存してください:

```csv
x1,x2,label
1.2,3.4,A
2.3,1.8,B
3.1,4.2,A
4.5,2.1,B
1.8,3.9,A
5.0,1.5,B
2.7,4.0,A
3.8,2.3,B
1.5,3.6,A
4.2,1.9,B
```

保存したら、1行目が `x1,x2,label` になっていることと、各行がカンマ区切りになっていることをもう一度確認してください。区切りがずれると、後の `read_csv` で列がうまく分かれません。

Pythonで生成することもできます:

```python
import csv

rows = [
    ["x1", "x2", "label"],
    [1.2, 3.4, "A"], [2.3, 1.8, "B"], [3.1, 4.2, "A"],
    [4.5, 2.1, "B"], [1.8, 3.9, "A"], [5.0, 1.5, "B"],
    [2.7, 4.0, "A"], [3.8, 2.3, "B"], [1.5, 3.6, "A"],
    [4.2, 1.9, "B"],
]
with open("data/sample.csv", "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(rows)
```

### 6.2.2 最小の読み込みと確認

最小例（雰囲気）:

```python
import pandas as pd


df = pd.read_csv("data/sample.csv")
print(df.head())
print(df.info())
print(df.isna().sum())
```

`df.head()` の出力は、たとえば次のように「先頭5行をざっと確認する」ために使います。

```text
	x1   x2 label
0  1.2  3.4     A
1  2.3  1.8     B
2  3.1  4.2     A
3  4.5  2.1     B
4  1.8  3.9     A
```

> [!NOTE]
> `pd` は pandas の短縮名です。`df` は "DataFrame"（表形式のデータ）の略で、pandasのコードではお決まりの変数名です。`.head()` は先頭5行、`.info()` は列の型、`.isna().sum()` は各列の欠損数を表示します

pandasの基本操作でつまずきやすいポイントは [pandas初級者に送りたいTips（Zenn）](https://zenn.dev/alivelimb/articles/20220430-pandas-beginner) にまとまっています。

## 6.3 可視化（Matplotlib）による確認

可視化は“かっこよさ”ではなく、次の確認に使います。

1) 外れ値があるか
2) 分布が歪んでいないか
3) 目的変数（y）と特徴量（X）の関係がありそうか

最小の可視化コード:

```python
import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("data/sample.csv")

# ヒストグラム（分布の確認）
df["x1"].hist(bins=20)
plt.title("x1の分布")
plt.xlabel("x1")
plt.ylabel("件数")
plt.show()

# 散布図（2変数の関係）
plt.scatter(df["x1"], df["x2"], alpha=0.5)
plt.xlabel("x1")
plt.ylabel("x2")
plt.title("x1 vs x2")
plt.show()
```

`plt.show()` を実行するとグラフが表示されます。ターミナルから実行している場合は、表示ウィンドウを閉じるまで次の処理に進まないことがあります。

まずは `hist`（分布） と `scatter`（関係）の2つだけ覚えれば、大半の初期確認はできます。

## 6.4 機械学習の最小フレームワーク（scikit-learn）

scikit-learn は、Pythonで機械学習モデルの学習と評価を行うための標準的なライブラリです。

### 6.4.1 主要用語

| 用語 | 意味 |
|---|---|
| 特徴量（X） | 入力にする列 |
| 目的変数（y） | 当てたい、または分類したい列 |
| 学習データ / テストデータ | 評価のために分けるデータ |
| train/test分割 | データを「学習用」と「評価用」に分けて、本番前に性能を測ること |

### 6.4.2 漏洩（leakage）に関する留意点

`leakage`（リーク、漏洩）とは、テストデータの情報を学習に混ぜてしまい、評価が実力より良く見えてしまう問題です。

起こりやすい順に並べると、次の流れです。

```mermaid
flowchart LR
	A[全データを見る] --> B[全データで平均や補完ルールを決める]
	B --> C[その後で train / test に分ける]
	C --> D[テストデータの情報が混ざる\n評価が良く見えすぎる]

	E[正しい順序: 先に train / test に分ける] --> F[train だけでルールを決める]
	F --> G[test に同じルールを適用する]
```

1) まだ分割していない全データを見る
2) その全データで平均や欠損補完ルールを決める
3) その後で train/test に分ける
4) テストデータの情報が先に混ざってしまい、成績が良く見える

例として、全データで平均や標準偏差を計算してから分割したり、時系列で未来の情報を使って特徴量を作ってしまったりすると、リークが起きやすくなります。

### 6.4.3 最小実装例（分類／回帰）

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.linear_model import LogisticRegression


df = pd.read_csv("data/sample.csv")

X = df[["x1", "x2"]]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
	X, y, test_size=0.2, random_state=0, stratify=y
)

model = LogisticRegression(max_iter=1000)
model.fit(X_train, y_train)

pred = model.predict(X_test)
print("acc=", accuracy_score(y_test, pred))
```

> [!NOTE]
> `X`（大文字）は入力データ（特徴量）、`y`（小文字）は予測したい値（目的変数）を表す機械学習の慣習です。`train_test_split` はデータを「学習用」と「テスト用」に分ける関数です。`test_size=0.2` は「20%をテスト用に使う」という意味です

> [!NOTE]
> `random_state=0` は「分け方を毎回同じにするための固定値」です。これを入れておくと、同じコードを再実行した時に結果がぶれにくくなります

> [!NOTE]
> `stratify=y` は、A/B の比率が学習用とテスト用で極端にずれないようにする指定です。特にデータが少ない時は、これを入れると評価が安定しやすくなります

> [!NOTE]
> `LogisticRegression` は、分類問題でよく使うシンプルなアルゴリズムです。ここでは「A か B か」を分ける最小例として使っています

> [!NOTE]
> `.fit()` は「学習データを使ってモデルを訓練する」、`.predict()` は「訓練済みモデルで予測する」という意味です。`accuracy_score` は「予測が正解とどれだけ一致したか」の割合（0〜1）を返します

### 6.4.4 パイプライン概念（概要）

前処理と学習を1つの流れにまとめると再現性が上がります。
scikit-learnの `Pipeline` クラスを使うと、前処理→学習を一体のオブジェクトとして扱えます。

scikit-learnとStreamlitを組み合わせた機械学習アプリの実践例は [君には今から3時間で機械学習Webアプリを作ってもらうよ（Zenn）](https://zenn.dev/alivelimb/articles/20220528-streamlit-ml-app) が参考になります。

## 学習ロードマップ（チェックリスト）

**数学・統計（必要性）**

- なぜ数学と統計学を学ぶのか
- 数学を学ぶ（微分）
- 数学を学ぶ（線形代数）
- 統計学を学ぶ（確率・統計学の用語の学習）
- 統計学を学ぶ（回帰）
- 統計学を学ぶ（分類）
- 統計学を学ぶ（クラスタリング）
- 復習して理解を深める
- 復習して理解を深める

※ 数学は“必要になった時に戻る”でOKです。最初は「評価がなぜ必要か」「平均/分散が何のためか」が分かれば前に進めます。

**データ分析（道具の使い方）**

- データ分析の概要を理解する
- NumPyの概要を理解する
- NumPyを使ってみる
- NumPyで配列の操作や演算を行う
- Matplotlibの概要を理解する
- Matplotlibでデータを可視化する
- Matplotlibで、可視化した複数のグラフを1つの描画キャンパス上で同時に表示する
- pandasの概要を理解する
- pandasを使いこなす
- pandasで作成したデータフレームからグラフ表示と基本統計量を求める

**機械学習（scikit-learn）**

- scikit-learnの概要を理解する
- scikit-learnで予測モデルを変更することで評価結果が変わることを確認する
- データの前処理を行う
- 回帰の手法を学ぶ #1
- 回帰の手法を学ぶ #2
- 分類の手法を学ぶ
- クラスタリングの手法を学ぶ
- 時系列分析の手法を学ぶ #1
- 時系列分析の手法を学ぶ #2

## 演習課題

- 小さなデータセットの集計と可視化
- 前処理→学習→評価の流れを体験（scikit-learn）

（おすすめ課題）

- 欠損の扱いを3通り試す（削除/埋める/別カテゴリ扱い）
- 指標を1つ変えてみる（分類: accuracy以外もある）

## 課題（任意）

- ノート（何がAPIで、何が学習かの整理）を作る

## 参考文献

- [Zenn - pandas初級者に送りたいTips](https://zenn.dev/alivelimb/articles/20220430-pandas-beginner) — pandasの基本操作からよくあるミスまで解説した初級者向けTips集
- [Zenn - 君には今から3時間で機械学習Webアプリを作ってもらうよ](https://zenn.dev/alivelimb/articles/20220528-streamlit-ml-app) — scikit-learnとStreamlitを組み合わせた機械学習アプリの実践
- [Zenn - Rye × uvでPython環境と機械学習環境を整える](https://zenn.dev/turing_motors/articles/0f1a764d14f581) — uvベースの機械学習開発環境セットアップ
- [Zenn - PythonでFFTを理解する ― NumPyで周波数スペクトルを可視化する](https://zenn.dev/kta805/articles/bc57fe3146025b) — NumPy/Matplotlibを使った可視化の実践例
- [Zenn - uv, ruff, devcontainer, Claude Codeを使ったモダンなPython開発環境のテンプレート](https://zenn.dev/mjun0812/articles/0ae2325d40ed20) — 再現可能なデータ分析環境のベストプラクティス
