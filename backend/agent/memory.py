"""
Manages the messages list sent to Claude.
Trims old tool results when the list grows large to stay within context limits.
"""
from __future__ import annotations

MAX_TOOL_RESULTS = 30  # keep most recent N tool result messages


class ConversationMemory:
    def __init__(self) -> None:
        self._messages: list[dict] = []

    def add(self, role: str, content) -> None:
        self._messages.append({"role": role, "content": content})

    def messages(self) -> list[dict]:
        return self._messages

    def trim(self) -> None:
        tool_result_indices = [
            i
            for i, m in enumerate(self._messages)
            if m["role"] == "user"
            and isinstance(m["content"], list)
            and any(b.get("type") == "tool_result" for b in m["content"])
        ]
        if len(tool_result_indices) > MAX_TOOL_RESULTS:
            cutoff = tool_result_indices[len(tool_result_indices) - MAX_TOOL_RESULTS]
            self._messages = self._messages[cutoff:]
