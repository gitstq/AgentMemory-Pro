# -*- coding: utf-8 -*-
"""
AgentMemory-Pro Agent 适配器基类

定义 Agent 适配器的统一接口，所有具体适配器都需继承此基类。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class AgentAdapter(ABC):
    """Agent 适配器抽象基类。

    定义了将记忆注入到不同 AI Agent 框架的标准接口。
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """适配器名称。"""
        ...

    @property
    @abstractmethod
    def config_file(self) -> str:
        """配置文件路径（相对于项目根目录）。"""
        ...

    @abstractmethod
    def inject_memory(self, memories: List[Dict[str, Any]]) -> str:
        """将记忆列表转换为 Agent 可识别的配置格式。

        Args:
            memories: 记忆字典列表。

        Returns:
            格式化后的配置内容字符串。
        """
        ...

    @abstractmethod
    def extract_context(self, output: str) -> List[str]:
        """从 Agent 输出中提取可能需要记忆的上下文信息。

        Args:
            output: Agent 的输出文本。

        Returns:
            提取的上下文信息列表。
        """
        ...

    def format_memory_entry(self, memory: Dict[str, Any]) -> str:
        """格式化单条记忆为文本条目。

        Args:
            memory: 记忆字典。

        Returns:
            格式化后的文本。
        """
        tags_str = ", ".join(memory.get("tags", []))
        category = memory.get("category", "general")
        content = memory.get("content", "")
        importance = memory.get("importance", 0.0)

        entry = f"[{category}] {content}"
        if tags_str:
            entry += f" (标签: {tags_str})"
        entry += f" [重要性: {importance:.1f}]"
        return entry
