# Strands Agent SDK Python - Docker環境

Strands Agent SDK Pythonを使用したAIエージェントのDocker環境です。

## 必要な環境

- Docker
- Docker Compose
- AWS認証情報（Bedrock Claudeへのアクセス権限）

## セットアップ

1. 環境変数ファイルを作成：

```bash
cp .env.example .env
```

1. `.env`ファイルを編集してAWS認証情報を設定：

```bash
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_REGION=us-east-1
```

1. IDEのコードジャンプのためPythonのローカル環境を作る

```bash
uv venv --python 3.13
uv pip install -r pyproject.toml
```

## 使い方

### Docker Composeで起動

```bash
docker-compose up -d
```

### ログを確認

```bash
docker-compose logs -f
```

### 停止

```bash
docker-compose down
```

## エンドポイント

- **ヘルスチェック**: `GET http://localhost:8080/ping`
- **エージェント呼び出し**: `POST http://localhost:8080/invocations`

### テスト例

```bash
# ヘルスチェック
curl http://localhost:8080/ping

# エージェント呼び出し
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "Hello, how are you?"}}'
```

## カスタマイズ

- `agent.py`: エージェントのロジックを編集
- `docker-compose.yml`: 環境変数やポート設定を変更
- `pyproject.toml`: 依存関係を追加

## MCP (Model Context Protocol) 設定

NotionとSlackのMCPサーバーが設定されています。詳細は[MCP_SETUP.md](./MCP_SETUP.md)を参照してください。

### 必要な環境変数
- `NOTION_API_KEY`: Notion Integration Token
- `SLACK_BOT_TOKEN`: Slack Bot User OAuth Token
- `SLACK_TEAM_ID`: Slack Workspace ID

## トラブルシューティング

コンテナが起動しない場合：

```bash
docker-compose logs strands-agent
```

再ビルドが必要な場合：

```bash
docker-compose up -d --build
```
