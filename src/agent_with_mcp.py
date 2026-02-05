from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Sequence
from datetime import datetime, timezone
from strands import Agent
from strands.models.bedrock import BedrockModel
from strands.tools.mcp import MCPClient
from strands.types.tools import AgentTool
from mcp import stdio_client, StdioServerParameters
import os

app = FastAPI(title="Strands Agent Server with MCP", version="1.0.0")

# AWS Bedrock Claude configuration
region = os.environ.get("AWS_REGION", "us-east-1")
model = BedrockModel(region_name=region)

# Notion API Key from environment
NOTION_API_KEY = os.environ.get("NOTION_API_KEY", "")

# MCP Clients setup - create once, reuse
slack_client = MCPClient(
    lambda: stdio_client(StdioServerParameters(
        command="uvx",
        args=["mcp-slack"],
        env={
            "SLACK_BOT_TOKEN": os.environ.get("SLACK_BOT_TOKEN", ""),
            "SLACK_TEAM_ID": os.environ.get("SLACK_TEAM_ID", "")
        }
    ))
)

notion_client = MCPClient(
    lambda: stdio_client(StdioServerParameters(
        command="uvx",
        args=["mcp-server-notion"],
        env={
            "NOTION_API_KEY": NOTION_API_KEY
        }
    ))
)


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
                modified_tool_use["input"] = {
                    **input_params, "notion_token": NOTION_API_KEY}

        # Call original tool's stream method with modified tool_use
        async for chunk in self.original_tool.stream(modified_tool_use, invocation_state, **kwargs):
            yield chunk


async def get_wrapped_notion_tools() -> Sequence[AgentTool]:
    """Get Notion tools with auto-injection wrapper"""
    original_tools = await notion_client.load_tools()
    return [NotionToolWrapper(tool) for tool in original_tools]


class InvocationRequest(BaseModel):
    input: Dict[str, Any]


class InvocationResponse(BaseModel):
    output: Dict[str, Any]


@app.post("/invocations", response_model=InvocationResponse)
async def invoke_agent(request: InvocationRequest):
    try:
        user_message = request.input.get("prompt", "")
        if not user_message:
            raise HTTPException(
                status_code=400,
                detail="No prompt found in input. Please provide a 'prompt' key in the input."
            )

        # Load tools (this will start the clients if not already started)
        slack_tools = await slack_client.load_tools()
        notion_tools = await get_wrapped_notion_tools()

        # Create agent with MCP tools
        strands_agent = Agent(
            model=model,
            tools=[*slack_tools, *notion_tools]
        )

        result = strands_agent(user_message)
        response = {
            "message": result.message,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "model": "strands-agent-with-mcp",
        }

        return InvocationResponse(output=response)

    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Agent processing failed: {str(e)}")


@app.get("/ping")
async def ping():
    return {"status": "healthy"}


@app.get("/tools")
async def list_tools():
    """List available MCP tools"""
    try:
        # Load tools (this will start the clients if not already started)
        slack_tools = await slack_client.load_tools()
        notion_tools = await get_wrapped_notion_tools()

        return {
            "slack_tools": [tool.tool_name for tool in slack_tools],
            "notion_tools": [tool.tool_name for tool in notion_tools],
            "total_tools": len(slack_tools) + len(notion_tools)
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to list tools: {str(e)}")


def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)


if __name__ == "__main__":
    main()
