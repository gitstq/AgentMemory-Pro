# -*- coding: utf-8 -*-
"""Agent 适配器模块"""

from .base import AgentAdapter
from .claude_code import ClaudeCodeAdapter
from .cursor import CursorAdapter
from .copilot import CopilotAdapter
from .windsurf import WindsurfAdapter

__all__ = [
    "AgentAdapter",
    "ClaudeCodeAdapter",
    "CursorAdapter",
    "CopilotAdapter",
    "WindsurfAdapter",
]

# Agent 名称到适配器的映射
ADAPTER_REGISTRY: dict = {
    "claude_code": ClaudeCodeAdapter,
    "cursor": CursorAdapter,
    "copilot": CopilotAdapter,
    "windsurf": WindsurfAdapter,
}


def get_adapter(agent_name: str) -> AgentAdapter:
    """根据 Agent 名称获取对应的适配器实例。

    Args:
        agent_name: Agent 名称，如 'claude_code', 'cursor' 等。

    Returns:
        对应的 AgentAdapter 实例。

    Raises:
        ValueError: 当 agent_name 不在支持的列表中时。
    """
    adapter_cls = ADAPTER_REGISTRY.get(agent_name)
    if adapter_cls is None:
        supported = ", ".join(ADAPTER_REGISTRY.keys())
        raise ValueError(f"不支持的 Agent: {agent_name}，支持的 Agent: {supported}")
    return adapter_cls()
