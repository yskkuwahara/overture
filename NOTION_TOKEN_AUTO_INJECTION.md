# Notion MCP トークン自動注入の実装

## 概要

`mcp-server-notion`のツールは、デフォルトで`notion_token`をツールパラメータとして要求します。この実装では、環境変数`NOTION_API_KEY`からトークンを自動的に注入するラッパークラスを作成しました。

## 問題

`mcp-server-notion`の`notion_create_page`ツールは、以下のように`notion_token`を必須パラメータとして定義しています:

```json
{
  "name": "notion_create_page",
  "inputSchema": {
    "type": "object",
    "required": ["notion_token", "parent_id", "title", "content"],
    "properties": {
      "notion_token": {"type": "string"},
      "parent_id": {"type": "string"},
      "title": {"type": "string"},
      "content": {"type": "string"}
    }
  }
}
```

これにより、エージェントを使用するたびにプロンプトでトークンを指定する必要がありました。

## 解決策

### NotionToolWrapperクラス

`strands.types.tools.AgentTool`を継承したラッパークラスを実装:

```python
class NotionToolWrapper(AgentTool):
    """Wrapper for Notion MCP tool that auto-injects notion_token from environment"""

    def __init__(self, original_tool: AgentTool):
        super().__init__()
        self.original_tool = original_tool
        self._tool_name = original_tool.tool_name
        self._tool_spec = original_tool.tool_spec.copy()

        # Modify tool spec to make notion_token optional
        if "inputSchema" in self._tool_spec and "json" in self._tool_spec["inputSchema"]:
            schema = self._tool_spec["inputSchema"]["json"]
            if "required" in schema and "notion_token" in schema["required"]:
                schema["required"] = [
                    r for r in schema["required"] if r != "notion_token"]
            if "properties" in schema and "notion_token" in schema["properties"]:
                schema["properties"]["notion_token"][
                    "description"] = "Notion API token (auto-injected from environment if not provided)"

    @property
    def tool_name(self) -> str:
        return self._tool_name

    @property
    def tool_spec(self) -> Dict[str, Any]:
        return self._tool_spec

    @property
    def tool_type(self) -> str:
        return self.original_tool.tool_type

    async def stream(self, tool_use, invocation_state: Dict[str, Any], **kwargs: Any):
        """Stream method required by AgentTool interface"""
        # Create a modified copy of tool_use with auto-injected notion_token
        modified_tool_use = dict(tool_use)
        
        # Auto-inject notion_token if not provided in the input
        if "input" in modified_tool_use and isinstance(modified_tool_use["input"], dict):
            input_params = modified_tool_use["input"]
            if "notion_token" not in input_params or not input_params.get("notion_token"):
                # Create a new dict with the injected token
                modified_tool_use["input"] = {**input_params, "notion_token": NOTION_API_KEY}
        
        # Call original tool's stream method with modified tool_use
        async for chunk in self.original_tool.stream(modified_tool_use, invocation_state, **kwargs):
            yield chunk
```

### 主要なポイント

1. **ツールスペックの修正**: `notion_token`を必須パラメータから削除し、オプショナルに変更
2. **tool_useの修正**: `stream()`メソッドで`tool_use.input`を修正し、トークンを注入
3. **不変性の考慮**: `tool_use`をコピーしてから修正（元のオブジェクトを変更しない）
4. **AgentToolインターフェースの実装**: 必要なプロパティとメソッドをすべて実装

## 使用方法

```python
# Notion MCP client setup
notion_client = MCPClient(
    lambda: stdio_client(StdioServerParameters(
        command="uvx",
        args=["mcp-server-notion"],
        env={
            "NOTION_API_KEY": NOTION_API_KEY
        }
    ))
)

# Wrap Notion tools with auto-injection
async def get_wrapped_notion_tools() -> Sequence[AgentTool]:
    """Get Notion tools with auto-injection wrapper"""
    original_tools = await notion_client.load_tools()
    return [NotionToolWrapper(tool) for tool in original_tools]

# Use wrapped tools in agent
notion_tools = await get_wrapped_notion_tools()
strands_agent = Agent(
    model=model,
    tools=[*slack_tools, *notion_tools]
)
```

## テスト結果

✅ **成功**: プロンプトに`notion_token`を指定せずにNotionページを作成できることを確認

```bash
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "prompt": "Notionのバーチャルライバーデータベース(parent_id: 2fe53d1449d980f79a9ffbec7e797a6e)に「環境変数テスト」という名前で「トークン自動注入のテスト」という内容のページを作成してください"
    }
  }'
```

**結果**:
- ページが正常に作成されました
- URL: https://www.notion.so/2fe53d1449d9818586a4e637d27ad079
- 環境変数からのトークン自動注入が正常に機能

## 実装ファイル

- `src/agent_with_mcp.py` - NotionToolWrapperクラスとMCP統合エージェント

## 今後の拡張

この実装パターンは、他のMCPツールにも適用できます:

- Slackトークンの自動注入
- その他のAPIキーやシークレットの自動注入
- ツールパラメータのデフォルト値設定
- ツールの動作カスタマイズ
