from typing import Any

from task.tools.base import BaseTool
from task.tools.memory.memory_store import LongTermMemoryStore
from task.tools.models import ToolCallParams


class DeleteMemoryTool(BaseTool):
    """
    Tool for deleting all long-term memories about the user.

    This permanently removes all stored memories from the system.
    Use with caution - this action cannot be undone.
    """

    def __init__(self, memory_store: LongTermMemoryStore):
        self.memory_store = memory_store

    @property
    def name(self) -> str:
        return "delete_all_memories"

    @property
    def description(self) -> str:
        return ("Permanently deletes ALL long-term memories about the user. "
                "This action cannot be undone. Use ONLY when the user explicitly requests to delete all their stored memories. "
                "IMPORTANT: Do NOT use this tool for deleting individual memories or when the user asks to forget something specific. "
                "This tool completely wipes out all stored information. Always confirm with the user before using this tool if the request is ambiguous.")

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {},
            "required": []
        }

    async def _execute(self, tool_call_params: ToolCallParams) -> str:
        result = await self.memory_store.delete_all_memories(
            api_key=tool_call_params.api_key
        )
        
        stage = tool_call_params.stage
        stage.append_content(f"## Memory Deletion:\n")
        stage.append_content(f"{result}\n")
        
        return result