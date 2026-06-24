# セットアップガイド

## 前提条件

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose (optional)
- AWS CLI configured with `claude-own` profile
- [ai-org-os](https://github.com/your-org/ai-org-os) が `../ai-org-os` にクローンされていること

## ローカル開発環境

### 1. Backend セットアップ

```bash
cd src/backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Frontend セットアップ

```bash
cd src/frontend
npm install
```

### 3. 環境変数の設定

```bash
cp .env.example .env
# .env を編集して必要な値を設定
```

### 4. 起動

#### Backend
```bash
cd src/backend
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uvicorn main:app --reload --port 8000
```

#### Frontend
```bash
cd src/frontend
npm start
```

## Docker を使った開発

```bash
docker-compose up
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## ai-org-os の準備

dev-vendor-sim は ai-org-os の Realm に Issue を投入します。

```bash
cd ../ai-org-os
# ai-org-os のセットアップ手順に従って Realm を起動
# 詳細は ai-org-os の README.md を参照
```

## トラブルシューティング

### AWS認証エラー
```bash
aws sts get-caller-identity --profile claude-own
```
で接続を確認してください。

### ai-org-os が見つからない
`AI_ORG_OS_PATH` を `.env` で正しく設定してください。

### ポート競合
`.env` で `BACKEND_PORT` / `FRONTEND_PORT` を変更してください。
