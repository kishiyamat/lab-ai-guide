# AIアプリケーション開発カリキュラム（v3 / 3フェーズ再編）

目的は「学生が迷わず、最短距離で“動くAIアプリ”まで到達する」ことです。
本目次は最大3階層（# / ## / ###）に揃えています。

この教材の到達目標（実装の使い分け）は次の通りです。

| 対象 | 実装の方針 |
|---|---|
| 自然言語（要約 / 生成 / QA など） | 任意の **LLM API（プロバイダは自由）** を利用 |
| 数値・分類など | scikit-learn で前処理 / 学習 / 評価を実施 |

## 再編の意図（3フェーズ）

| フェーズ | 位置づけ |
|---|---|
| フェーズ1 | 基礎と開発準備。迷わず作り始められる状態にする |
| フェーズ2 | アプリ化。アウトプットの枠組みを作る |
| フェーズ3 | AI利用と運用。LLM / API / 分析 / NLP を統合して価値にする |

---

# フェーズ1 基礎と開発準備

| 章 | 節 | 扱う内容 | 章資料 |
|---|---|---|---|
| 第1章 ITリテラシー | 全体 | 開発で詰まった時の切り分け、基本用語、ブラウザ / OS / ターミナル / API の関係 | [docs/chapters/ch01_it_literacy.md](chapters/ch01_it_literacy.md) |
| 第2章 開発環境と基本ツール | 2.1 VS Code・ターミナル・ファイル | VS Code / Python拡張、環境構築、ターミナルとは何か、Python実行の流れ、ディレクトリ構造、拡張子、エラーの読み方 | [docs/chapters/ch02_env_and_tools.md](chapters/ch02_env_and_tools.md) |
| 第2章 開発環境と基本ツール | 2.2 Linuxとコマンドライン | ファイルシステム（絶対パス・相対パス）、基本コマンド（ls / pwd / cd）、ファイル操作、標準入出力、権限 | [docs/chapters/ch02_env_and_tools.md](chapters/ch02_env_and_tools.md) |
| 第2章 開発環境と基本ツール | 2.3 GitとGitHub | バージョン管理の役割、基本操作（init / add / commit）、リモート操作（clone / push / pull）、ブランチ | [docs/chapters/ch02_env_and_tools.md](chapters/ch02_env_and_tools.md) |
| 第3章 Python基礎 | 3.1 Python概要 | Pythonの特徴、Python実行環境 | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |
| 第3章 Python基礎 | 3.2 基本文法 | 変数、データ型、演算子 | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |
| 第3章 Python基礎 | 3.3 データ構造 | リスト、辞書、タプル、セット | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |
| 第3章 Python基礎 | 3.4 制御構文 | if文、for文、while文 | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |
| 第3章 Python基礎 | 3.5 関数 | 関数定義、引数、戻り値 | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |
| 第3章 Python基礎 | 3.6 クラスとエラー対応 | クラス、日付・時刻、例外、try / except | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |
| 第3章 Python基礎 | 3.7 パッケージ管理（uv） | uvとは何か、仮想環境、パッケージ管理（uv add / uv sync） | [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md) |

---

# フェーズ2 アプリ化（アウトプットの枠組み）

| 章 | 節 | 扱う内容 | 章資料 |
|---|---|---|---|
| 第4章 Webアプリ開発（Streamlit） | 4.1 フレームワークという概念 | ライブラリとの違い、入力→処理→出力の枠組みを先に作る意義 | [docs/chapters/ch04_streamlit_and_deploy.md](chapters/ch04_streamlit_and_deploy.md) |
| 第4章 Webアプリ開発（Streamlit） | 4.2 Streamlit | Streamlit概要、UI要素（ボタン / テキスト入力） | [docs/chapters/ch04_streamlit_and_deploy.md](chapters/ch04_streamlit_and_deploy.md) |
| 第4章 Webアプリ開発（Streamlit） | 4.3 デプロイ（Streamlit Community Cloud） | アプリ公開の流れ、環境変数 / Secrets、ログとトラブルシュート | [docs/chapters/ch04_streamlit_and_deploy.md](chapters/ch04_streamlit_and_deploy.md) |

---

# フェーズ3 AI利用と運用（LLM/API/分析/NLP）

| 章 | 節 | 扱う内容 | 章資料 |
|---|---|---|---|
| 第5章 生成AIの基礎 | 5.1 生成AIの仕組み | LLM、テキスト生成 | [docs/chapters/ch05_genai_basics.md](chapters/ch05_genai_basics.md) |
| 第5章 生成AIの基礎 | 5.2 プロンプト設計 | プロンプト構造（指示 / 入力 / 出力形式）、基本テクニック | [docs/chapters/ch05_genai_basics.md](chapters/ch05_genai_basics.md) |
| 第5章 生成AIの基礎 | 5.3 LLM API利用（キー管理中心） | APIの基礎、APIキー管理、PythonからのAPI利用 | [docs/chapters/ch05_genai_basics.md](chapters/ch05_genai_basics.md) |
| 第6章 データ分析と機械学習（APIとの違い） | 6.1 API利用と機械学習の違い | API利用（既存AI利用）、機械学習（モデル学習） | [docs/chapters/ch06_data_analysis_vs_api.md](chapters/ch06_data_analysis_vs_api.md) |
| 第6章 データ分析と機械学習（APIとの違い） | 6.2 Pythonデータ分析 | NumPy、pandas、Matplotlib | [docs/chapters/ch06_data_analysis_vs_api.md](chapters/ch06_data_analysis_vs_api.md) |
| 第6章 データ分析と機械学習（APIとの違い） | 6.3 scikit-learn | データ前処理、モデル学習、モデル評価 | [docs/chapters/ch06_data_analysis_vs_api.md](chapters/ch06_data_analysis_vs_api.md) |
| 第7章 自然言語処理（NLP）入門 | 7.1 NLPの全体像 | 用途 / シーン（分類・検索・要約・生成など） | [docs/chapters/ch07_nlp_basics.md](chapters/ch07_nlp_basics.md) |
| 第7章 自然言語処理（NLP）入門 | 7.2 テキスト前処理 | 正規化、トークン化、ストップワード | [docs/chapters/ch07_nlp_basics.md](chapters/ch07_nlp_basics.md) |
| 第7章 自然言語処理（NLP）入門 | 7.3 ベクトル化とモデル | Word2Vec / spaCy / transformers（BERT）、GPT-2（文章生成の例） | [docs/chapters/ch07_nlp_basics.md](chapters/ch07_nlp_basics.md) |
| 第8章 AIアプリ設計 | 8.1 入出力設計 | JSON形式、データ構造 | [docs/chapters/ch08_app_design.md](chapters/ch08_app_design.md) |
| 第8章 AIアプリ設計 | 8.2 システム設計 | キャッシュ、非同期処理、APIコスト管理 | [docs/chapters/ch08_app_design.md](chapters/ch08_app_design.md) |
