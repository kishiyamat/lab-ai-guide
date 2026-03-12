# 研究室向け 自習プラン（12ステップ）

- 形式: 1段階ごとに 60–90分程度を目安に進める
- 最終ステップ: 「動くAIアプリ（Streamlit）」を自分で動かして説明できる状態を目指す
- パッケージ管理: uv 前提
- API章の最重要: **キー管理・漏洩防止**

## 実装の目標（使い分け）

- 自然言語の処理（要約/生成/質問応答など）: **任意のLLM API（プロバイダは自由）**
- 数値・特徴量にもとづく回帰/分類など: **scikit-learn**

## 全体像（12ステップ）

参照（章資料）:

- ITリテラシー: [docs/chapters/ch01_it_literacy.md](chapters/ch01_it_literacy.md)
- 開発環境: [docs/chapters/ch02_env_and_tools.md](chapters/ch02_env_and_tools.md)
- Python基礎（uv含む）: [docs/chapters/ch03_python_basics.md](chapters/ch03_python_basics.md)
- Streamlit（フレームワーク/デプロイ概念）: [docs/chapters/ch04_streamlit_and_deploy.md](chapters/ch04_streamlit_and_deploy.md)
- 生成AI（基礎+API利用/キー管理）: [docs/chapters/ch05_genai_basics.md](chapters/ch05_genai_basics.md)
- データ分析と機械学習: [docs/chapters/ch06_data_analysis_vs_api.md](chapters/ch06_data_analysis_vs_api.md)
- 自然言語処理（NLP）: [docs/chapters/ch07_nlp_basics.md](chapters/ch07_nlp_basics.md)
- アプリ設計: [docs/chapters/ch08_app_design.md](chapters/ch08_app_design.md)
- OS別セットアップ: [docs/setup/README.md](setup/README.md)

| 段階 | 面 | 主題 | 到達目標（最小） | 自習課題（例） |
|---:|---|---|---|---|
| 1 | 1 | ITリテラシー / VS Code・実行 + Linux基礎 | 開発の全体像と、最低限のコマンド操作が分かる | 用語の1行説明 + コマンド練習 |
| 2 | 1 | Git基礎 | add/commit/push ができる | 演習repoにpush |
| 3 | 1 | Python基礎① | 型/リスト/辞書を使える | データ整形ミニ課題 |
| 4 | 1 | Python基礎② | 関数/例外で安全に書ける | 例外処理付き実装 |
| 5 | 1 | uv（依存関係と実行環境） | venv + init + add/sync で再現可能に | `uv`で環境再現 |
| 6 | 2 | Streamlit入門（フレームワーク） | 入力→処理→出力の最小UIを作れる | 最小UIを作る |
| 7 | 3 | 生成AI基礎 | LLMとプロンプトの基本が分かる | プロンプト改善ログ |
| 8 | 3 | APIキー管理 | `.env`/環境変数/.gitignore ができる | 漏洩チェック手順 |
| 9 | 3 | API実装（まずCLI） | PythonからAPI呼び出しできる | CLIチャット作成 |
| 10 | 3 | 分析とML | API利用とMLの違いを説明できる | pandas可視化 |
| 11 | 3 | 自然言語処理（NLP） | 前処理〜モデルの地図が分かる | 前処理→簡単な結果確認 |
| 12 | 3 | デプロイ・設計 | 公開+設計（Secrets/ログ/コスト/キャッシュ） | 最終まとめメモや動作確認 |

## 運用メモ（提出なし）

- この教材は「提出」を前提にしません。各回の課題は理解を深めるための任意の演習です。
- 最終ステップでは「動くものを自分で説明できる」ことを重視します（URL公開でもローカル実行でもOK）。
