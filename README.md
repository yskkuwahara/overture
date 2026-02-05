# Strands Agent SDK Python - Docker環境

Strands Agent SDK Pythonを使用したAIエージェントのDocker環境です。MCP (Model Context Protocol)を通じてSlackとNotionに接続できます。

## 必要な環境

- Docker
- Docker Compose
- AWS認証情報（Bedrock Claudeへのアクセス権限）
- Slack Bot Token（MCP用）
- Notion API Key（MCP用）

## セットアップ

1. 環境変数ファイルを作成：

```bash
cp .env.example .env
```

1. `.env`ファイルを編集して認証情報を設定：

```bash
# AWS Bedrock
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_REGION=ap-northeast-1

# Slack (MCP)
SLACK_BOT_TOKEN=xoxe.xoxb-...
SLACK_TEAM_ID=T055113LX

# Notion (MCP)
NOTION_API_KEY=ntn_...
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
- **利用可能なツール一覧**: `GET http://localhost:8080/tools`
- **エージェント呼び出し**: `POST http://localhost:8080/invocations`

### テスト例

```bash
# ヘルスチェック
curl http://localhost:8080/ping

# 利用可能なMCPツールを確認
curl http://localhost:8080/tools

# Slackチャンネル情報を取得
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "Slackの#generalチャンネルの情報を教えてください"}}'

# Slackにメッセージを送信
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "#generalチャンネルに「テストメッセージ」を送信してください"}}'
```

## 利用可能なMCPツール

### Slack (9ツール)
- `send_message` - メッセージ送信
- `list_channels` - チャンネル一覧取得
- `get_channel_history` - チャンネル履歴取得
- `list_users` - ユーザー一覧取得
- `create_channel` - チャンネル作成
- `archive_channel` - チャンネルアーカイブ
- `join_channel` - チャンネル参加
- `add_reaction` - リアクション追加
- `upload_file` - ファイルアップロード

### Notion (1ツール)
- `notion_create_page` - ページ作成

## ファイル構成

- `src/agent.py`: 基本的なStrands Agentアプリケーション（MCPなし）
- `src/agent_with_mcp.py`: MCP統合版のStrands Agentアプリケーション
- `docker-compose.yml`: Docker Compose設定（srcディレクトリをマウント）
- `Dockerfile`: Dockerイメージビルド定義
- `pyproject.toml`: Python依存関係
- `.env.example`: 環境変数テンプレート

## 開発

srcディレクトリはコンテナとホストマシンで共有されているため、ローカルでコードを編集すると即座にコンテナに反映されます。

```bash
# コードを編集後、コンテナを再起動
docker-compose restart
```

## MCP (Model Context Protocol) 設定

NotionとSlackのMCPサーバーが設定されています。詳細は[MCP_SETUP.md](./MCP_SETUP.md)を参照してください。

## トラブルシューティング

コンテナが起動しない場合：

```bash
docker-compose logs strands-agent
```

再ビルドが必要な場合：

```bash
docker-compose up -d --build
```

## 参考資料

- [Strands Agents Documentation](https://strandsagents.com/latest/documentation/)
- [MCP Test Results](./MCP_TEST_RESULTS.md)
- [MCP Setup Guide](./MCP_SETUP.md)
