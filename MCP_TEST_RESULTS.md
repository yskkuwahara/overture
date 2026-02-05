# MCP動作確認結果

## 成功

Strands AgentコンテナからMCPを通じてSlackとNotionのツールを正常に利用できることを確認しました。

## Slack MCP - 動作確認済み ✅

### 取得した#generalチャンネル情報

- **チャンネル名**: general
- **チャンネルID**: C055113UP
- **タイプ**: パブリックチャンネル
- **メンバー数**: 1人
- **トピック**: "Company-wide announcements and work-based matters"
- **目的**: "This channel is for team-wide communication and announcements. All team members are in this channel."

### 利用可能なSlackツール (9ツール)
1. `send_message` - メッセージ送信
2. `list_channels` - チャンネル一覧取得
3. `get_channel_history` - チャンネル履歴取得
4. `list_users` - ユーザー一覧取得
5. `create_channel` - チャンネル作成
6. `archive_channel` - チャンネルアーカイブ
7. `join_channel` - チャンネル参加
8. `add_reaction` - リアクション追加
9. `upload_file` - ファイルアップロード

## Notion MCP - 動作確認済み ✅

### テスト結果

✅ **Notionデータベースへのページ作成成功**

**テストデータベース:**
- データベース名: バーチャルライバー
- データベースID: `2fe53d1449d980f79a9ffbec7e797a6e`
- プロパティ: 「名前」(title), 「テキスト」(rich_text)

**作成されたページ:**
1. **直接API経由**: MCPテストページ
   - URL: https://www.notion.so/MCP-2fe53d1449d98109a044e1b91894d3b3
   - 内容: これはMCPからの自動作成テストです。作成日時: 2026-02-05 12:30

2. **MCP経由**: MCP経由テスト2
   - URL: https://www.notion.so/MCP-2-2fe53d1449d9810bbda0f64380a4f474
   - 内容: MCPツールから作成されたページです

### 利用可能なNotionツール (1ツール)
1. `notion_create_page` - ページ作成

### notion_create_pageツールの仕様

**必要なパラメータ（すべて必須）:**
- `notion_token` (string): Notion APIトークン
- `parent_id` (string): 親ページまたはデータベースのID
- `title` (string): ページのタイトル
- `content` (string): ページの内容

**動作確認:**
- ✅ ツールの認識と仕様取得が正常に動作
- ✅ エージェントがツールのパラメータを正しく理解
- ✅ **Notionデータベースへのページ作成が成功**
- ✅ 作成されたページがNotionで確認可能

**注意事項:**
- ~~`notion_token`は現在、プロンプトで明示的に指定する必要がある~~
- ~~環境変数からの自動取得は、mcp-server-notionの実装により未対応~~
- ✅ **環境変数からのトークン自動注入を実装済み** (2026-02-05更新)
- Notion Integrationがデータベースに招待されている必要がある

### 環境変数からのトークン自動注入 (2026-02-05追加)

**実装内容:**
- `NotionToolWrapper`クラスを作成し、Notionツールをラップ
- `stream()`メソッドで`tool_use.input`を修正し、`notion_token`を自動注入
- ツールスペックを修正して`notion_token`をオプショナルに変更

**テスト結果:** ✅ 成功

```bash
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "prompt": "Notionのバーチャルライバーデータベース(parent_id: 2fe53d1449d980f79a9ffbec7e797a6e)に「環境変数テスト」という名前で「トークン自動注入のテスト」という内容のページを作成してください"
    }
  }'
```

**作成されたページ:**
- **タイトル**: 環境変数テスト
- **URL**: https://www.notion.so/2fe53d1449d9818586a4e637d27ad079
- **内容**: トークン自動注入のテスト
- **特記事項**: プロンプトに`notion_token`を指定せずに実行成功

## 修正した問題

**問題**: MCPClientの二重起動エラー

```
MCPClientInitializationError: the client session is currently running
```

**原因**:
- コンテキストマネージャー内で`load_tools()`を呼ぶと、内部で`start()`が呼ばれる
- コンテキストマネージャーの`__enter__`でも`start()`が呼ばれる
- 結果として二重起動になる

**解決策**:
- コンテキストマネージャーを使わず、`load_tools()`を直接呼ぶ
- `load_tools()`が内部で自動的に`start()`を呼び、クライアントを管理
- グローバルにMCPClientインスタンスを作成し、複数のリクエストで再利用

## 使用方法

```bash
# ツール一覧を確認
curl http://localhost:8080/tools

# Slackチャンネル情報を取得
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "Slackの#generalチャンネルの情報を教えてください"}}'

# Notionツールの仕様を確認
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"input": {"prompt": "notion_create_pageツールの詳細な仕様を教えてください"}}'
```

## 実装ファイル

- `src/agent_with_mcp.py` - MCP統合エージェント
- `src/agent.py` - 基本エージェント（MCPなし）
- `Dockerfile` - Dockerイメージ定義
- `docker-compose.yml` - Slack/Notionの環境変数とボリュームマウント設定

## 結論

✅ Strands AgentコンテナからMCPを実行できることを確認
✅ Slackの#generalチャンネル情報を正常に取得
✅ NotionとSlackのMCPツールが利用可能
✅ エージェントがツールの仕様を理解し、適切に使用
✅ srcディレクトリのボリュームマウントで開発効率向上
