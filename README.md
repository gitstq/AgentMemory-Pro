# AgentMemory-Pro

轻量级 AI Agent 跨会话持久化记忆引擎。

为 Claude Code、Cursor、Copilot、Windsurf 等 AI 编码 Agent 提供持久化记忆能力。

## 特性

- 纯 Python 实现，零外部依赖
- TF-IDF + BM25 混合评分语义检索
- 记忆重要性衰减机制
- 多 Agent 框架适配
- TUI 管理面板
- JSON 导入/导出

## 安装

```bash
pip install -e .
```

## 快速开始

```bash
# 初始化数据库
agentmemory init

# 添加记忆
agentmemory add --agent claude_code --content "项目使用 FastAPI 框架" --category tech --tags python,fastapi

# 搜索记忆
agentmemory search "FastAPI"

# 列出记忆
agentmemory list

# 查看统计
agentmemory stats

# 打开 TUI 管理面板
agentmemory dashboard
```

## 许可证

MIT
