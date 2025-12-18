import json
from typing import Any

from task.tools.base import BaseTool
from task.tools.memory._models import MemoryData
from task.tools.memory.memory_store import LongTermMemoryStore
from task.tools.models import ToolCallParams


class SearchMemoryTool(BaseTool):
    """
    Tool for searching long-term memories about the user.

    Performs semantic search over stored memories to find relevant information.
    """

    def __init__(self, memory_store: LongTermMemoryStore):
        self.memory_store = memory_store


    @property
    def name(self) -> str:
        return "search_memory"

    @property
    def description(self) -> str:
        return ("Searches long-term memories about the user using semantic similarity. "
                "Use this tool when you need to recall information about the user that was stored in previous conversations. "
                "Examples: user's location (for weather queries), preferences, personal information, goals, or context. "
                "The query can be a question or keywords. The tool returns the most relevant memories. "
                "IMPORTANT: Always search memories before answering questions that might depend on user-specific information. "
                "If no memories are found, proceed with general knowledge or ask the user for clarification.")

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query. Can be a question or keywords to find relevant memories"
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of most relevant memories to return.",
                    "minimum": 1,
                    "maximum": 20,
                    "default": 5
                }
            },
            "required": ["query"]
        }


    async def _execute(self, tool_call_params: ToolCallParams) -> str:
        arguments = json.loads(tool_call_params.tool_call.function.arguments)
        query = arguments["query"]
        top_k = arguments.get("top_k", 5)
        
        results = await self.memory_store.search_memories(
            api_key=tool_call_params.api_key,
            query=query,
            top_k=top_k
        )
        
        stage = tool_call_params.stage
        stage.append_content(f"## Search Query: {query}\n\n")
        
        if not results:
            final_result = "No memories found."
            stage.append_content(f"**Result**: {final_result}\n")
            return final_result
        
        stage.append_content("## Found Memories:\n\n")
        markdown_lines = []
        for idx, memory in enumerate(results, 1):
            markdown_lines.append(f"### Memory {idx}")
            markdown_lines.append(f"- **Content**: {memory.content}")
            markdown_lines.append(f"- **Category**: {memory.category}")
            if memory.topics:
                markdown_lines.append(f"- **Topics**: {', '.join(memory.topics)}")
            markdown_lines.append("")
        
        final_result = "\n".join(markdown_lines)
        stage.append_content(final_result)
        
        return final_result
