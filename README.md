<p align="center">
  <h1 align="center">🧠 AgentMemory-Pro</h1>
  <p align="center">
    <strong>轻量级 AI Agent 跨会话持久化记忆引擎</strong><br/>
    <em>Lightweight AI Agent Cross-Session Persistent Memory Engine</em>
  </p>
  <p align="center">
    <a href="#-简体中文">简体中文</a> ·
    <a href="#-繁體中文">繁體中文</a> ·
    <a href="#-english">English</a>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+" />
    <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License" />
    <img src="https://img.shields.io/badge/Dependencies-Zero-orange.svg" alt="Zero Dependencies" />
    <img src="https://img.shields.io/badge/Tests-51%20Passed-brightgreen.svg" alt="51 Tests Passed" />
  </p>
</p>

---

# 🇨🇳 简体中文

## 🎉 项目介绍

**AgentMemory-Pro** 是一款专为 AI 编码 Agent 设计的**跨会话持久化记忆引擎**。它解决了当前主流 AI 编码工具（Claude Code、Cursor、Copilot、Windsurf 等）在会话结束后**丢失所有上下文记忆**的核心痛点。

每次启动新的编码会话时，AI Agent 都是从"失忆"状态开始——你需要反复告知项目架构、技术选型、编码规范等关键信息。AgentMemory-Pro 让 AI Agent 拥有**持久化记忆能力**，跨会话保留关键上下文，大幅提升编码效率。

### ✨ 灵感来源

受 GitHub Trending 热门项目 `agentmemory` 启发，本项目采用**完全独立自研**的技术方案，使用纯 Python 标准库实现，无任何外部依赖，并增加了多项差异化功能。

### 🌟 自研差异化亮点

- 🐍 **纯 Python 标准库** — 零外部依赖，`pip install` 即可使用，无需安装 Node.js 或其他运行时
- 🔍 **TF-IDF + BM25 混合语义搜索** — 双引擎评分，中英文混合分词，精准召回相关记忆
- ⏳ **智能记忆衰减算法** — 基于时间衰减 + 访问频率加成，自动淘汰过时记忆，保持记忆库精炼
- 🤖 **四大 Agent 框架适配** — 一键注入记忆到 Claude Code / Cursor / Copilot / Windsurf 配置文件
- 📊 **TUI 管理面板** — 终端内可视化浏览、搜索、管理所有记忆
- 📦 **JSON 导入/导出** — 支持记忆数据的备份、迁移、共享

---

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🧠 **持久化存储** | 基于 SQLite WAL 模式，高性能、高可靠、支持并发读写 |
| 🔍 **语义搜索** | TF-IDF + BM25 双引擎混合评分，支持中英文混合查询 |
| ⏳ **智能衰减** | 时间衰减（λ=0.01 指数衰减）+ 访问频率加成（每次 +0.1），自动管理记忆生命周期 |
| 🤖 **多 Agent 适配** | Claude Code（CLAUDE.md）、Cursor（.cursor/rules）、Copilot（copilot-instructions.md）、Windsurf（.windsurfrules） |
| 📊 **TUI 面板** | curses 驱动的终端管理面板，支持分页浏览、实时搜索、统计概览 |
| 📦 **导入/导出** | JSON 格式导入导出，支持增量导入（自动跳过重复） |
| 🏷️ **分类标签** | 支持按 Agent、分类、标签多维度组织记忆 |
| 📈 **统计分析** | 总量统计、按 Agent 分布、按分类分布、时间趋势分析 |
| 🧪 **完整测试** | 51 个单元测试覆盖核心功能，确保代码质量 |
| 🚀 **零依赖** | 仅使用 Python 标准库，Python 3.8+ 即可运行 |

---

## 🚀 快速开始

### 环境要求

- **Python** 3.8 或更高版本
- **操作系统**：Linux / macOS / Windows
- **无其他依赖** — 纯标准库实现

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/AgentMemory-Pro.git
cd AgentMemory-Pro

# 安装（开发模式）
pip install -e .
```

### 一分钟上手

```bash
# 1️⃣ 初始化记忆数据库
agentmemory init

# 2️⃣ 添加记忆
agentmemory add --agent claude_code --content "本项目使用 FastAPI 框架，Python 3.11" --category tech --tags python,fastapi

agentmemory add --agent claude_code --content "数据库使用 PostgreSQL，ORM 用 SQLAlchemy" --category tech --tags database,postgresql

agentmemory add --agent cursor --content "代码风格遵循 PEP 8，使用 Black 格式化" --category convention --tags style,black

# 3️⃣ 搜索记忆
agentmemory search "数据库"

# 4️⃣ 列出所有记忆
agentmemory list --agent claude_code

# 5️⃣ 查看统计信息
agentmemory stats

# 6️⃣ 注入记忆到 Agent 配置文件
agentmemory inject --agent claude_code --limit 10

# 7️⃣ 打开 TUI 管理面板
agentmemory dashboard
```

---

## 📖 详细使用指南

### CLI 命令完整参考

#### `init` — 初始化数据库

```bash
agentmemory init
```

在当前目录创建 `.agentmemory/` 目录和 SQLite 数据库文件。首次使用前必须执行。

#### `add` — 添加记忆

```bash
agentmemory add --agent <agent名称> --content <记忆内容> [--category <分类>] [--tags <标签1,标签2>]
```

**参数说明**：

| 参数 | 必填 | 说明 |
|------|------|------|
| `--agent` | ✅ | Agent 名称，如 `claude_code`、`cursor`、`copilot`、`windsurf` |
| `--content` | ✅ | 记忆内容文本 |
| `--category` | ❌ | 分类，如 `tech`、`convention`、`architecture`、`note` |
| `--tags` | ❌ | 逗号分隔的标签列表 |

**示例**：

```bash
# 添加技术栈记忆
agentmemory add --agent claude_code --content "前端使用 React + TypeScript，状态管理用 Zustand" --category tech --tags react,typescript,zustand

# 添加编码规范记忆
agentmemory add --agent cursor --content "所有 API 接口必须编写 OpenAPI 文档" --category convention --tags api,docs

# 添加架构决策记忆
agentmemory add --agent copilot --content "采用微服务架构，服务间通过 gRPC 通信" --category architecture --tags microservice,grpc
```

#### `search` — 搜索记忆

```bash
agentmemory search <查询关键词> [--agent <agent名称>] [--limit <数量>]
```

使用 TF-IDF + BM25 混合评分进行语义搜索，返回最相关的记忆列表。

```bash
# 全局搜索
agentmemory search "数据库"

# 指定 Agent 搜索
agentmemory search "API" --agent claude_code

# 限制返回数量
agentmemory search "React" --limit 5
```

#### `list` — 列出记忆

```bash
agentmemory list [--agent <agent名称>] [--category <分类>] [--limit <数量>] [--offset <偏移>]
```

```bash
# 列出所有记忆
agentmemory list

# 按 Agent 过滤
agentmemory list --agent cursor

# 按分类过滤
agentmemory list --category tech

# 分页查看（每页 10 条，第 2 页）
agentmemory list --limit 10 --offset 10
```

#### `delete` — 删除记忆

```bash
agentmemory delete <记忆ID>
```

#### `stats` — 统计信息

```bash
agentmemory stats
```

显示记忆总量、按 Agent 分布、按分类分布等统计信息。

#### `inject` — 注入记忆到 Agent

```bash
agentmemory inject --agent <agent名称> [--limit <数量>]
```

根据 Agent 类型，将记忆写入对应的配置文件：

| Agent | 配置文件路径 | 格式 |
|-------|-------------|------|
| `claude_code` | `CLAUDE.md` | Markdown |
| `cursor` | `.cursor/rules` | Markdown |
| `copilot` | `.github/copilot-instructions.md` | Markdown |
| `windsurf` | `.windsurfrules` | Markdown |

#### `export` / `import` — 导入导出

```bash
# 导出所有记忆
agentmemory export --output memories.json

# 按 Agent 导出
agentmemory export --agent claude_code --output claude_memories.json

# 导入记忆（自动跳过重复 ID）
agentmemory import memories.json
```

#### `dashboard` — TUI 管理面板

```bash
agentmemory dashboard
```

在终端中打开可视化管理面板，支持：
- 📋 浏览记忆列表（分页）
- 🔍 实时搜索过滤
- 📊 查看统计概览
- ⌨️ 快捷键操作（↑↓ 导航，/ 搜索，q 退出）

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖哲学** — 仅使用 Python 标准库，降低安装门槛，避免依赖冲突
2. **Agent 无关性** — 通过适配器模式支持多种 AI Agent，易于扩展新 Agent
3. **记忆生命周期管理** — 通过衰减算法自动管理记忆的新鲜度，避免记忆库膨胀
4. **本地优先** — 所有数据存储在本地 SQLite，保护隐私，无需联网

### 技术选型

| 组件 | 选型 | 原因 |
|------|------|------|
| 存储引擎 | SQLite | 标准库内置，零配置，WAL 模式高性能 |
| 搜索引擎 | TF-IDF + BM25 | 经典信息检索算法，无需外部依赖 |
| 终端 UI | curses | 标准库内置，跨平台终端 UI |
| CLI 框架 | argparse | 标准库内置，稳定可靠 |

### 后续迭代计划

- [ ] 🔌 MCP Server 适配 — 作为 MCP 工具供 Claude Desktop 等调用
- [ ] 🌐 Web Dashboard — 基于 HTTP 的可视化面板
- [ ] 🔄 自动记忆提取 — 从 Git 提交记录自动提取项目知识
- [ ] 📎 文件关联 — 记忆关联到具体代码文件
- [ ] 🔗 多设备同步 — 通过 Git 或 WebDAV 实现跨设备记忆同步
- [ ] 🧠 LLM 增强 — 集成 LLM 进行记忆摘要和智能关联

---

## 📦 安装与部署

### 从源码安装

```bash
git clone https://github.com/gitstq/AgentMemory-Pro.git
cd AgentMemory-Pro
pip install -e .
```

### 验证安装

```bash
agentmemory --version
agentmemory --help
```

### 数据存储位置

记忆数据存储在当前工作目录的 `.agentmemory/` 子目录中：

```
.agentmemory/
└── memories.db    # SQLite 数据库文件
```

> 💡 **提示**：建议将 `.agentmemory/` 添加到 `.gitignore`，避免将个人记忆数据提交到代码仓库。

---

## 🤝 贡献指南

欢迎社区贡献！请遵循以下规范：

### 提交 PR

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feat/your-feature`
3. 提交代码：`git commit -m "feat: 添加你的特性"`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 Pull Request

### 提交规范

遵循 Angular 提交规范：

| 类型 | 说明 |
|------|------|
| `feat` | 新增功能 |
| `fix` | 修复问题 |
| `docs` | 文档更新 |
| `refactor` | 代码重构 |
| `test` | 测试相关 |
| `chore` | 构建/工具相关 |

### Issue 反馈

- 🐛 Bug 报告：请附上复现步骤和运行环境
- 💡 功能建议：请描述使用场景和期望行为
- ❓ 使用疑问：请先查阅文档和已有 Issue

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2026 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

# 🇹🇼 繁體中文

## 🎉 專案介紹

**AgentMemory-Pro** 是一款專為 AI 編碼 Agent 設計的**跨會話持久化記憶引擎**。它解決了目前主流 AI 編碼工具（Claude Code、Cursor、Copilot、Windsurf 等）在會話結束後**遺失所有上下文記憶**的核心痛點。

每次啟動新的編碼會話時，AI Agent 都是從「失憶」狀態開始——你需要反覆告知專案架構、技術選型、編碼規範等關鍵資訊。AgentMemory-Pro 讓 AI Agent 擁有**持久化記憶能力**，跨會話保留關鍵上下文，大幅提升編碼效率。

### ✨ 靈感來源

受 GitHub Trending 熱門專案 `agentmemory` 啟發，本專案採用**完全獨立自研**的技術方案，使用純 Python 標準庫實現，無任何外部依賴，並增加了多項差異化功能。

### 🌟 自研差異化亮點

- 🐍 **純 Python 標準庫** — 零外部依賴，`pip install` 即可使用，無需安裝 Node.js 或其他執行時
- 🔍 **TF-IDF + BM25 混合語義搜索** — 雙引擎評分，中英文混合分詞，精準召回相關記憶
- ⏳ **智慧記憶衰減演算法** — 基於時間衰減 + 存取頻率加成，自動淘汰過時記憶，保持記憶庫精煉
- 🤖 **四大 Agent 框架適配** — 一鍵注入記憶到 Claude Code / Cursor / Copilot / Windsurf 設定檔
- 📊 **TUI 管理面板** — 終端內視覺化瀏覽、搜索、管理所有記憶
- 📦 **JSON 匯入/匯出** — 支援記憶資料的備份、遷移、共享

---

## ✨ 核心特性

| 特性 | 說明 |
|------|------|
| 🧠 **持久化儲存** | 基於 SQLite WAL 模式，高效能、高可靠、支援並發讀寫 |
| 🔍 **語義搜索** | TF-IDF + BM25 雙引擎混合評分，支援中英文混合查詢 |
| ⏳ **智慧衰減** | 時間衰減（λ=0.01 指數衰減）+ 存取頻率加成（每次 +0.1），自動管理記憶生命週期 |
| 🤖 **多 Agent 適配** | Claude Code（CLAUDE.md）、Cursor（.cursor/rules）、Copilot（copilot-instructions.md）、Windsurf（.windsurfrules） |
| 📊 **TUI 面板** | curses 驅動的終端管理面板，支援分頁瀏覽、即時搜索、統計概覽 |
| 📦 **匯入/匯出** | JSON 格式匯入匯出，支援增量匯入（自動跳過重複） |
| 🏷️ **分類標籤** | 支援按 Agent、分類、標籤多維度組織記憶 |
| 📈 **統計分析** | 總量統計、按 Agent 分佈、按分類分佈、時間趨勢分析 |
| 🧪 **完整測試** | 51 個單元測試覆蓋核心功能，確保程式碼品質 |
| 🚀 **零依賴** | 僅使用 Python 標準庫，Python 3.8+ 即可執行 |

---

## 🚀 快速開始

### 環境要求

- **Python** 3.8 或更高版本
- **作業系統**：Linux / macOS / Windows
- **無其他依賴** — 純標準庫實現

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/AgentMemory-Pro.git
cd AgentMemory-Pro

# 安裝（開發模式）
pip install -e .
```

### 一分鐘上手

```bash
# 1️⃣ 初始化記憶資料庫
agentmemory init

# 2️⃣ 新增記憶
agentmemory add --agent claude_code --content "本專案使用 FastAPI 框架，Python 3.11" --category tech --tags python,fastapi

agentmemory add --agent claude_code --content "資料庫使用 PostgreSQL，ORM 用 SQLAlchemy" --category tech --tags database,postgresql

agentmemory add --agent cursor --content "程式碼風格遵循 PEP 8，使用 Black 格式化" --category convention --tags style,black

# 3️⃣ 搜索記憶
agentmemory search "資料庫"

# 4️⃣ 列出所有記憶
agentmemory list --agent claude_code

# 5️⃣ 查看統計資訊
agentmemory stats

# 6️⃣ 注入記憶到 Agent 設定檔
agentmemory inject --agent claude_code --limit 10

# 7️⃣ 開啟 TUI 管理面板
agentmemory dashboard
```

---

## 📖 詳細使用指南

### CLI 命令完整參考

#### `init` — 初始化資料庫

```bash
agentmemory init
```

在目前目錄建立 `.agentmemory/` 目錄和 SQLite 資料庫檔案。首次使用前必須執行。

#### `add` — 新增記憶

```bash
agentmemory add --agent <Agent名稱> --content <記憶內容> [--category <分類>] [--tags <標籤1,標籤2>]
```

**參數說明**：

| 參數 | 必填 | 說明 |
|------|------|------|
| `--agent` | ✅ | Agent 名稱，如 `claude_code`、`cursor`、`copilot`、`windsurf` |
| `--content` | ✅ | 記憶內容文字 |
| `--category` | ❌ | 分類，如 `tech`、`convention`、`architecture`、`note` |
| `--tags` | ❌ | 逗號分隔的標籤列表 |

**範例**：

```bash
# 新增技術棧記憶
agentmemory add --agent claude_code --content "前端使用 React + TypeScript，狀態管理用 Zustand" --category tech --tags react,typescript,zustand

# 新增編碼規範記憶
agentmemory add --agent cursor --content "所有 API 介面必須編寫 OpenAPI 文件" --category convention --tags api,docs

# 新增架構決策記憶
agentmemory add --agent copilot --content "採用微服務架構，服務間透過 gRPC 通訊" --category architecture --tags microservice,grpc
```

#### `search` — 搜索記憶

```bash
agentmemory search <查詢關鍵詞> [--agent <Agent名稱>] [--limit <數量>]
```

使用 TF-IDF + BM25 混合評分進行語義搜索，傳回最相關的記憶列表。

```bash
# 全域搜索
agentmemory search "資料庫"

# 指定 Agent 搜索
agentmemory search "API" --agent claude_code

# 限制傳回數量
agentmemory search "React" --limit 5
```

#### `list` — 列出記憶

```bash
agentmemory list [--agent <Agent名稱>] [--category <分類>] [--limit <數量>] [--offset <偏移>]
```

#### `delete` — 刪除記憶

```bash
agentmemory delete <記憶ID>
```

#### `stats` — 統計資訊

```bash
agentmemory stats
```

#### `inject` — 注入記憶到 Agent

```bash
agentmemory inject --agent <Agent名稱> [--limit <數量>]
```

根據 Agent 類型，將記憶寫入對應的設定檔：

| Agent | 設定檔路徑 | 格式 |
|-------|-----------|------|
| `claude_code` | `CLAUDE.md` | Markdown |
| `cursor` | `.cursor/rules` | Markdown |
| `copilot` | `.github/copilot-instructions.md` | Markdown |
| `windsurf` | `.windsurfrules` | Markdown |

#### `export` / `import` — 匯入匯出

```bash
# 匯出所有記憶
agentmemory export --output memories.json

# 按 Agent 匯出
agentmemory export --agent claude_code --output claude_memories.json

# 匯入記憶（自動跳過重複 ID）
agentmemory import memories.json
```

#### `dashboard` — TUI 管理面板

```bash
agentmemory dashboard
```

在終端中開啟視覺化管理面板，支援：
- 📋 瀏覽記憶列表（分頁）
- 🔍 即時搜索過濾
- 📊 查看統計概覽
- ⌨️ 快捷鍵操作（↑↓ 導航，/ 搜索，q 退出）

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴哲學** — 僅使用 Python 標準庫，降低安裝門檻，避免依賴衝突
2. **Agent 無關性** — 透過適配器模式支援多種 AI Agent，易於擴展新 Agent
3. **記憶生命週期管理** — 透過衰減演算法自動管理記憶的新鮮度，避免記憶庫膨脹
4. **本地優先** — 所有資料儲存在本地 SQLite，保護隱私，無需連網

### 後續迭代計畫

- [ ] 🔌 MCP Server 適配 — 作為 MCP 工具供 Claude Desktop 等呼叫
- [ ] 🌐 Web Dashboard — 基於 HTTP 的視覺化面板
- [ ] 🔄 自動記憶提取 — 從 Git 提交記錄自動提取專案知識
- [ ] 📎 檔案關聯 — 記憶關聯到具體程式碼檔案
- [ ] 🔗 多裝置同步 — 透過 Git 或 WebDAV 實現跨裝置記憶同步
- [ ] 🧠 LLM 增強 — 整合 LLM 進行記憶摘要和智慧關聯

---

## 📦 安裝與部署

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/AgentMemory-Pro.git
cd AgentMemory-Pro
pip install -e .
```

### 驗證安裝

```bash
agentmemory --version
agentmemory --help
```

### 資料儲存位置

記憶資料儲存在目前工作目錄的 `.agentmemory/` 子目錄中：

```
.agentmemory/
└── memories.db    # SQLite 資料庫檔案
```

> 💡 **提示**：建議將 `.agentmemory/` 加入 `.gitignore`，避免將個人記憶資料提交到程式碼倉庫。

---

## 🤝 貢獻指南

歡迎社群貢獻！請遵循以下規範：

### 提交 PR

1. Fork 本倉庫
2. 建立特性分支：`git checkout -b feat/your-feature`
3. 提交程式碼：`git commit -m "feat: 新增你的特性"`
4. 推送分支：`git push origin feat/your-feature`
5. 提交 Pull Request

### 提交規範

遵循 Angular 提交規範：

| 類型 | 說明 |
|------|------|
| `feat` | 新增功能 |
| `fix` | 修復問題 |
| `docs` | 文件更新 |
| `refactor` | 程式碼重構 |
| `test` | 測試相關 |
| `chore` | 建構/工具相關 |

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

# 🇬🇧 English

## 🎉 Introduction

**AgentMemory-Pro** is a **cross-session persistent memory engine** designed specifically for AI coding agents. It solves the critical pain point of mainstream AI coding tools (Claude Code, Cursor, Copilot, Windsurf, etc.) **losing all context memory** after a session ends.

Every time you start a new coding session, your AI agent begins with a "blank slate" — you need to repeatedly inform it about your project architecture, tech stack, coding conventions, and other critical information. AgentMemory-Pro gives AI agents **persistent memory capabilities**, retaining key context across sessions and dramatically boosting coding efficiency.

### ✨ Inspiration

Inspired by the GitHub Trending project `agentmemory`, this project uses a **completely independent, self-developed** technical approach built entirely with Python's standard library — zero external dependencies — with several differentiated features.

### 🌟 Differentiated Highlights

- 🐍 **Pure Python Standard Library** — Zero external dependencies, works with just `pip install`, no Node.js or other runtimes needed
- 🔍 **TF-IDF + BM25 Hybrid Semantic Search** — Dual-engine scoring with mixed Chinese/English tokenization for precise memory recall
- ⏳ **Smart Memory Decay Algorithm** — Time-based decay + access frequency boosting, automatically pruning stale memories to keep your memory store lean
- 🤖 **Four Agent Framework Adapters** — One-click memory injection into Claude Code / Cursor / Copilot / Windsurf config files
- 📊 **TUI Management Dashboard** — Terminal-based visual browsing, searching, and management of all memories
- 📦 **JSON Import/Export** — Backup, migrate, and share memory data with ease

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🧠 **Persistent Storage** | SQLite WAL mode — high performance, high reliability, concurrent read/write support |
| 🔍 **Semantic Search** | TF-IDF + BM25 dual-engine hybrid scoring with Chinese/English mixed query support |
| ⏳ **Smart Decay** | Time decay (λ=0.01 exponential) + access frequency boost (+0.1 per access), automatic memory lifecycle management |
| 🤖 **Multi-Agent Adapters** | Claude Code (CLAUDE.md), Cursor (.cursor/rules), Copilot (copilot-instructions.md), Windsurf (.windsurfrules) |
| 📊 **TUI Dashboard** | curses-driven terminal dashboard with paginated browsing, real-time search, and statistics overview |
| 📦 **Import/Export** | JSON format import/export with incremental import support (auto-skip duplicates) |
| 🏷️ **Categories & Tags** | Multi-dimensional memory organization by Agent, category, and tags |
| 📈 **Analytics** | Total count, per-Agent distribution, per-category distribution, time trend analysis |
| 🧪 **Comprehensive Tests** | 51 unit tests covering all core functionality |
| 🚀 **Zero Dependencies** | Python standard library only, runs on Python 3.8+ |

---

## 🚀 Quick Start

### Requirements

- **Python** 3.8 or higher
- **OS**: Linux / macOS / Windows
- **No other dependencies** — pure standard library implementation

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/AgentMemory-Pro.git
cd AgentMemory-Pro

# Install (development mode)
pip install -e .
```

### One-Minute Guide

```bash
# 1️⃣ Initialize the memory database
agentmemory init

# 2️⃣ Add memories
agentmemory add --agent claude_code --content "This project uses FastAPI framework, Python 3.11" --category tech --tags python,fastapi

agentmemory add --agent claude_code --content "Database uses PostgreSQL, ORM is SQLAlchemy" --category tech --tags database,postgresql

agentmemory add --agent cursor --content "Code style follows PEP 8, formatted with Black" --category convention --tags style,black

# 3️⃣ Search memories
agentmemory search "database"

# 4️⃣ List all memories
agentmemory list --agent claude_code

# 5️⃣ View statistics
agentmemory stats

# 6️⃣ Inject memories into Agent config
agentmemory inject --agent claude_code --limit 10

# 7️⃣ Open TUI dashboard
agentmemory dashboard
```

---

## 📖 Detailed Usage Guide

### CLI Command Reference

#### `init` — Initialize Database

```bash
agentmemory init
```

Creates a `.agentmemory/` directory and SQLite database file in the current directory. Must be run before first use.

#### `add` — Add Memory

```bash
agentmemory add --agent <agent_name> --content <memory_content> [--category <category>] [--tags <tag1,tag2>]
```

**Parameters**:

| Parameter | Required | Description |
|-----------|----------|-------------|
| `--agent` | ✅ | Agent name: `claude_code`, `cursor`, `copilot`, `windsurf` |
| `--content` | ✅ | Memory content text |
| `--category` | ❌ | Category: `tech`, `convention`, `architecture`, `note` |
| `--tags` | ❌ | Comma-separated tag list |

**Examples**:

```bash
# Add tech stack memory
agentmemory add --agent claude_code --content "Frontend uses React + TypeScript, state management with Zustand" --category tech --tags react,typescript,zustand

# Add coding convention memory
agentmemory add --agent cursor --content "All API endpoints must have OpenAPI documentation" --category convention --tags api,docs

# Add architecture decision memory
agentmemory add --agent copilot --content "Microservices architecture, services communicate via gRPC" --category architecture --tags microservice,grpc
```

#### `search` — Search Memories

```bash
agentmemory search <query> [--agent <agent_name>] [--limit <count>]
```

Uses TF-IDF + BM25 hybrid scoring for semantic search, returning the most relevant memories.

```bash
# Global search
agentmemory search "database"

# Agent-specific search
agentmemory search "API" --agent claude_code

# Limit results
agentmemory search "React" --limit 5
```

#### `list` — List Memories

```bash
agentmemory list [--agent <agent_name>] [--category <category>] [--limit <count>] [--offset <offset>]
```

#### `delete` — Delete Memory

```bash
agentmemory delete <memory_id>
```

#### `stats` — Statistics

```bash
agentmemory stats
```

Displays total memory count, per-Agent distribution, per-category distribution, and more.

#### `inject` — Inject Memories into Agent

```bash
agentmemory inject --agent <agent_name> [--limit <count>]
```

Writes memories to the corresponding Agent config file:

| Agent | Config File Path | Format |
|-------|-----------------|--------|
| `claude_code` | `CLAUDE.md` | Markdown |
| `cursor` | `.cursor/rules` | Markdown |
| `copilot` | `.github/copilot-instructions.md` | Markdown |
| `windsurf` | `.windsurfrules` | Markdown |

#### `export` / `import` — Export/Import

```bash
# Export all memories
agentmemory export --output memories.json

# Export by Agent
agentmemory export --agent claude_code --output claude_memories.json

# Import memories (auto-skips duplicate IDs)
agentmemory import memories.json
```

#### `dashboard` — TUI Dashboard

```bash
agentmemory dashboard
```

Opens a visual management dashboard in your terminal with:
- 📋 Paginated memory browsing
- 🔍 Real-time search filtering
- 📊 Statistics overview
- ⌨️ Keyboard shortcuts (↑↓ navigate, / search, q quit)

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero-Dependency Philosophy** — Python standard library only, minimal installation friction, no dependency conflicts
2. **Agent Agnostic** — Adapter pattern supports multiple AI Agents, easy to extend for new ones
3. **Memory Lifecycle Management** — Decay algorithm automatically manages memory freshness, preventing memory bloat
4. **Local-First** — All data stored in local SQLite, privacy-preserving, no internet required

### Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| Storage Engine | SQLite | Built into stdlib, zero-config, WAL mode for high performance |
| Search Engine | TF-IDF + BM25 | Classic IR algorithms, no external dependencies needed |
| Terminal UI | curses | Built into stdlib, cross-platform terminal UI |
| CLI Framework | argparse | Built into stdlib, stable and reliable |

### Roadmap

- [ ] 🔌 MCP Server Adapter — Expose as MCP tools for Claude Desktop and others
- [ ] 🌐 Web Dashboard — HTTP-based visual dashboard
- [ ] 🔄 Auto Memory Extraction — Automatically extract project knowledge from Git commit history
- [ ] 📎 File Associations — Link memories to specific code files
- [ ] 🔗 Multi-Device Sync — Cross-device memory sync via Git or WebDAV
- [ ] 🧠 LLM Enhancement — Integrate LLM for memory summarization and intelligent association

---

## 📦 Installation & Deployment

### Install from Source

```bash
git clone https://github.com/gitstq/AgentMemory-Pro.git
cd AgentMemory-Pro
pip install -e .
```

### Verify Installation

```bash
agentmemory --version
agentmemory --help
```

### Data Storage Location

Memory data is stored in the `.agentmemory/` subdirectory of your current working directory:

```
.agentmemory/
└── memories.db    # SQLite database file
```

> 💡 **Tip**: Consider adding `.agentmemory/` to your `.gitignore` to avoid committing personal memory data to your code repository.

---

## 🤝 Contributing

Community contributions are welcome! Please follow these guidelines:

### Submitting a PR

1. Fork this repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m "feat: add your feature"`
4. Push the branch: `git push origin feat/your-feature`
5. Submit a Pull Request

### Commit Convention

Follow the Angular commit convention:

| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation update |
| `refactor` | Code refactoring |
| `test` | Test-related |
| `chore` | Build/tooling |

### Issue Reporting

- 🐛 Bug reports: Please include reproduction steps and runtime environment
- 💡 Feature requests: Please describe the use case and expected behavior
- ❓ Usage questions: Please check the documentation and existing issues first

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2026 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```
