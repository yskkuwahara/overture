from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
from datetime import datetime, timezone
from strands import Agent
from strands.models.bedrock import BedrockModel
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters
import os

app = FastAPI(title="Strands Agent Server with MCP", version="1.0.0")

# AWS Bedrock Claude configuration
region = os.environ.get("AWS_REGION", "us-east-1")
model = BedrockModel(region_name=region)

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
            "NOTION_API_KEY": os.environ.get("NOTION_API_KEY", "")
        }
    ))
)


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
        notion_tools = await notion_client.load_tools()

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
        notion_tools = await notion_client.load_tools()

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
