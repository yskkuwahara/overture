# MCP (Model Context Protocol) セットアップガイド

このプロジェクトでは、NotionとSlackのMCPサーバーが設定されています。

## 前提条件

- `uv`がインストールされていること（Pythonパッケージマネージャー）
- 各サービスのAPIキー/トークンを取得済みであること

## 設定済みMCPサーバー

### 1. Notion MCP Server

**機能:**
- Notionページの作成、読み取り、更新
- データベースのクエリ
- ページコンテンツの検索

**必要な環境変数:**
- `NOTION_API_KEY`: Notion Integration Token

**取得方法:**
1. [Notion Integrations](https://www.notion.so/my-integrations)にアクセス
2. "New integration"をクリック
3. 名前を設定して作成
4. "Internal Integration Token"をコピー
5. `.env`ファイルに`NOTION_API_KEY`として設定
6. 使用したいNotionページで、Integration を招待（Share → Invite → 作成したIntegration）

### 2. Slack MCP Server

**機能:**
- メッセージの送信
- チャンネル情報の取得
- ユーザー情報の取得
- チャンネル履歴の読み取り

**必要な環境変数:**
- `SLACK_BOT_TOKEN`: Slack Bot User OAuth Token
- `SLACK_TEAM_ID`: Slack Workspace ID

**取得方法:**

#### Bot Tokenの取得:
1. [Slack API](https://api.slack.com/apps)にアクセス
2. "Create New App" → "From scratch"
3. App名とWorkspaceを選択
4. "OAuth & Permissions"に移動
5. "Bot Token Scopes"で以下のスコープを追加:
   - `channels:history`
   - `channels:read`
   - `chat:write`
   - `users:read`
   - `groups:history`
   - `groups:read`
6. "Install to Workspace"をクリック
7. "Bot User OAuth Token" (xoxb-で始まる)をコピー
8. `.env`ファイルに`SLACK_BOT_TOKEN`として設定

#### Team IDの取得:
1. Slackアプリで、Workspace名をクリック
2. "Settings & administration" → "Workspace settings"
3. URLの最後の部分がTeam ID（例: `T01234ABCDE`）
4. `.env`ファイルに`SLACK_TEAM_ID`として設定

## セットアップ手順

1. `.env.example`を`.env`にコピー:
```bash
cp .env.example .env
```

2. `.env`ファイルを編集して、各APIキー/トークンを設定:
```bash
# Notion
NOTION_API_KEY=secret_xxxxxxxxxxxxx

# Slack
SLACK_BOT_TOKEN=xoxb-xxxxxxxxxxxxx
SLACK_TEAM_ID=T01234ABCDE
```

3. Kiroを再起動するか、MCPサーバービューから再接続

## 使用方法

### Kiro内でMCPツールを使用

MCPサーバーが正常に接続されると、Kiroのチャットで以下のように使用できます:

**Notionの例:**
```
"新しいNotionページを作成して、今日のミーティングメモを追加してください"
```

**Slackの例:**
```
"#generalチャンネルに「デプロイ完了しました」というメッセージを送信してください"
```

## トラブルシューティング

### MCPサーバーが接続できない場合

1. **uvがインストールされているか確認:**
```bash
uv --version
```

2. **環境変数が正しく設定されているか確認:**
```bash
echo $NOTION_API_KEY
echo $SLACK_BOT_TOKEN
```

3. **MCPサーバーを手動でテスト:**
```bash
# Notion
NOTION_API_KEY=your_key uvx mcp-server-notion

# Slack
SLACK_BOT_TOKEN=your_token SLACK_TEAM_ID=your_id uvx mcp-server-slack
```

4. **Kiroのログを確認:**
   - Kiro Feature Panel → MCP Servers → サーバー名をクリック → ログを確認

### よくあるエラー

**"Authentication failed":**
- APIキー/トークンが正しいか確認
- Notionの場合、Integrationがページに招待されているか確認
- Slackの場合、必要なスコープが付与されているか確認

**"Server not found":**
- `uv`がインストールされているか確認
- パスが通っているか確認

## 参考リンク

- [Notion API Documentation](https://developers.notion.com/)
- [Slack API Documentation](https://api.slack.com/)
- [MCP Documentation](https://modelcontextprotocol.io/)
