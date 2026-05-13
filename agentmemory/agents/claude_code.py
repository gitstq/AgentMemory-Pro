# -*- coding: utf-8 -*-
"""
AgentMemory-Pro Claude Code 适配器

生成 CLAUDE.md 格式的记忆注入内容，供 Claude Code 使用。
"""

from typing import Any, Dict, List

from .base import AgentAdapter


class ClaudeCodeAdapter(AgentAdapter):
    """Claude Code Agent 适配器。

    将记忆注入到 CLAUDE.md 文件中，Claude Code 会自动读取此文件作为上下文。
    """

    @property
    def name(self) -> str:
        """适配器名称。"""
        return "claude_code"

    @property
    def config_file(self) -> str:
        """配置文件路径。"""
        return "CLAUDE.md"

    def inject_memory(self, memories: List[Dict[str, Any]]) -> str:
        """将记忆转换为 CLAUDE.md 格式。

        Args:
            memories: 记忆字典列表。

        Returns:
            CLAUDE.md 格式的内容字符串。
        """
        if not memories:
            return "# Project Memory\n\nNo memories available.\n"

        lines = [
            "# Project Memory",
            "",
            "> 以下内容由 AgentMemory-Pro 自动生成和管理。",
            "> 请勿手动编辑此文件中的记忆部分，使用 `agentmemory` 命令管理。",
            "",
        ]

        # 按分类分组
        categories: Dict[str, List[Dict]] = {}
        for mem in memories:
            cat = mem.get("category", "general")
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(mem)

        for category, cat_memories in categories.items():
            lines.append(f"## {category}")
            lines.append("")
            for mem in cat_memories:
                entry = self.format_memory_entry(mem)
                lines.append(f"- {entry}")
            lines.append("")

        return "\n".join(lines)

    def extract_context(self, output: str) -> List[str]:
        """从 Claude Code 输出中提取上下文信息。

        查找输出中以特定标记开头的行。

        Args:
            output: Claude Code 的输出文本。

        Returns:
            提取的上下文信息列表。
        """
        contexts = []
        lines = output.split("\n")
        for line in lines:
            line = line.strip()
            # 查找可能包含重要信息的行
            if line.startswith("TODO:") or line.startswith("NOTE:"):
                contexts.append(line)
            elif line.startswith("决策:") or line.startswith("结论:"):
                contexts.append(line)
        return contexts
