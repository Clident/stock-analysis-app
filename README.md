# 米国株・日本株分析Webアプリ

日本株、米国株、米国ETFの価格推移と基本的なリスク・リターン指標を確認するための Streamlit アプリです。Python、pandas、Plotly、yfinance を使ったデータ分析とWebアプリ化の展示を目的としています。

## アプリの開き方

GitHub リポジトリ:

https://github.com/Clident/stock-analysis-app

このURLはソースコードのURLです。Webアプリとして公開アクセスするには、Streamlit Community Cloud へのデプロイが必要です。

ローカルで確認する場合:

```bash
pip install -r requirements.txt
streamlit run app.py
```

起動後、ブラウザで以下を開きます。

```text
http://localhost:8501
```

公開URLは Streamlit Community Cloud でデプロイ後に発行されます。発行後、ここにURLを追記してください。

## 主な機能

- 日本株、米国株、米国ETFの株価データ取得
- 現在値、累積リターン、年率リターン、年率ボラティリティ、最大ドローダウン、シャープレシオの表示
- 終値、20日移動平均、60日移動平均、出来高、ドローダウンの可視化
- 最大3銘柄の累積パフォーマンス比較
- 日本語・中国語の表示切り替え
- ルールベースの分析サマリー表示

## 使用技術

- Python
- Streamlit
- pandas
- numpy
- yfinance
- Plotly
- pytest

## スクリーンショット

Streamlit Community Cloud へデプロイ後、アプリ画面のスクリーンショットをここに追加してください。

## ローカル実行方法

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 依存関係のインストール

Python 3.10 以上を推奨します。仮想環境を作成してから、以下を実行します。

```bash
pip install -r requirements.txt
```

## Streamlit の起動

```bash
streamlit run app.py
```

ブラウザで表示されたローカルURLを開くと、アプリを確認できます。

## GitHub へのアップロード

```bash
git init
git add .
git commit -m "Initial stock analysis app"
git branch -M main
git remote add origin https://github.com/your-name/stock-analysis-app.git
git push -u origin main
```

## Streamlit Community Cloud へのデプロイ

1. GitHub にこのリポジトリをアップロードします。
2. Streamlit Community Cloud にログインします。
3. New app から対象リポジトリを選択します。
4. Main file path に `app.py` を指定します。
5. Deploy を実行します。

## 対応する銘柄コード形式

- 日本株: Yahoo Finance 形式（例: `7203.T`, `6758.T`, `9984.T`）
- 米国株: ティッカー（例: `AAPL`, `MSFT`, `NVDA`）
- 米国ETF: ティッカー（例: `QQQM`, `VOO`, `SMH`）

## 既知の制限

- yfinance から取得できるデータに依存します。
- 株価データには遅延、欠損、取得失敗が含まれる場合があります。
- ログイン、ポートフォリオ保存、売買推奨、価格予測は行いません。
- 為替換算は行いません。

## データ來源

株価データは yfinance を通じて Yahoo Finance の公開データを取得します。

## 投資に関する免責事項

本アプリはデータ分析および技術展示を目的としており、投資助言を提供するものではありません。株価データには遅延や欠損が含まれる場合があります。投資判断は利用者自身の責任で行ってください。

## 中文说明

本项目是一个用于求职面试展示的美股・日股分析 Web 应用。GitHub 地址是代码地址，不等于公开网页地址。要公开访问，需要部署到 Streamlit Community Cloud；本地运行后可打开 `http://localhost:8501`。本应用仅用于数据分析和技术展示，不构成任何投资建议。
