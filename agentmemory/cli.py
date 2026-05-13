# -*- coding: utf-8 -*-
"""
AgentMemory-Pro CLI 主入口

提供命令行接口，支持记忆的增删改查、搜索、导入导出、统计和 TUI 管理面板。
"""

import argparse
import os
import sys
import tempfile
from typing import List, Optional

from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """创建 CLI 参数解析器。

    Returns:
        配置好的 ArgumentParser 实例。
    """
    parser = argparse.ArgumentParser(
        prog="agentmemory",
        description="AgentMemory-Pro - 轻量级 AI Agent 跨会话持久化记忆引擎",
        epilog="示例: agentmemory add --agent claude_code --content '项目使用 FastAPI 框架' --category tech --tags python,fastapi",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"AgentMemory-Pro v{__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # init 命令
    init_parser = subparsers.add_parser("init", help="初始化记忆数据库")
    init_parser.add_argument(
        "--db", type=str, default=None,
        help="数据库文件路径（默认: ~/.agentmemory/memory.db）",
    )

    # add 命令
    add_parser = subparsers.add_parser("add", help="添加一条新记忆")
    add_parser.add_argument("--agent", type=str, required=True, help="Agent 名称")
    add_parser.add_argument("--content", type=str, required=True, help="记忆内容")
    add_parser.add_argument("--category", type=str, default="general", help="记忆分类（默认: general）")
    add_parser.add_argument("--tags", type=str, default=None, help="标签，逗号分隔")

    # search 命令
    search_parser = subparsers.add_parser("search", help="搜索记忆")
    search_parser.add_argument("query", type=str, help="搜索查询文本")
    search_parser.add_argument("--agent", type=str, default=None, help="按 Agent 过滤")
    search_parser.add_argument("--limit", type=int, default=10, help="返回数量限制（默认: 10）")

    # list 命令
    list_parser = subparsers.add_parser("list", help="列出记忆")
    list_parser.add_argument("--agent", type=str, default=None, help="按 Agent 过滤")
    list_parser.add_argument("--category", type=str, default=None, help="按分类过滤")
    list_parser.add_argument("--limit", type=int, default=20, help="返回数量限制（默认: 20）")

    # delete 命令
    delete_parser = subparsers.add_parser("delete", help="删除一条记忆")
    delete_parser.add_argument("id", type=int, help="记忆 ID")

    # stats 命令
    stats_parser = subparsers.add_parser("stats", help="显示记忆统计信息")

    # inject 命令
    inject_parser = subparsers.add_parser("inject", help="注入记忆到 Agent 配置文件")
    inject_parser.add_argument("--agent", type=str, required=True, help="Agent 名称")
    inject_parser.add_argument("--limit", type=int, default=10, help="注入记忆数量限制（默认: 10）")
    inject_parser.add_argument("--output", type=str, default=None, help="输出文件路径（默认: 标准输出）")

    # export 命令
    export_parser = subparsers.add_parser("export", help="导出记忆为 JSON 文件")
    export_parser.add_argument("--output", type=str, default=None, help="输出文件路径（默认: 标准输出）")
    export_parser.add_argument("--agent", type=str, default=None, help="按 Agent 过滤")

    # import 命令
    import_parser = subparsers.add_parser("import", help="从 JSON 文件导入记忆")
    import_parser.add_argument("file", type=str, help="JSON 文件路径")

    # dashboard 命令
    dashboard_parser = subparsers.add_parser("dashboard", help="打开 TUI 管理面板")

    return parser


def cmd_init(args: argparse.Namespace) -> int:
    """执行 init 命令，初始化数据库。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine

    db_path = args.db
    try:
        engine = MemoryEngine(db_path=db_path)
        actual_db = engine.store.db_path
        engine.close()
        print(f"记忆数据库初始化成功: {actual_db}")
        return 0
    except Exception as e:
        print(f"初始化失败: {e}", file=sys.stderr)
        return 1


def cmd_add(args: argparse.Namespace) -> int:
    """执行 add 命令，添加一条新记忆。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine
    from .utils.helpers import parse_tags

    try:
        engine = MemoryEngine()
        tags = parse_tags(args.tags)
        memory_id = engine.add_memory(
            agent=args.agent,
            content=args.content,
            category=args.category,
            tags=tags,
        )
        engine.close()
        print(f"记忆已添加，ID: {memory_id}")
        return 0
    except Exception as e:
        print(f"添加记忆失败: {e}", file=sys.stderr)
        return 1


def cmd_search(args: argparse.Namespace) -> int:
    """执行 search 命令，搜索记忆。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine
    from .utils.helpers import truncate_text

    try:
        engine = MemoryEngine()
        results = engine.search_memories(
            query=args.query,
            agent=args.agent,
            limit=args.limit,
        )
        engine.close()

        if not results:
            print("未找到匹配的记忆。")
            return 0

        print(f"找到 {len(results)} 条匹配结果：\n")
        for r in results:
            content = truncate_text(r["content"], 60)
            print(f"  [ID:{r['id']}] (score: {r['score']}) {content}")
        return 0
    except Exception as e:
        print(f"搜索失败: {e}", file=sys.stderr)
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    """执行 list 命令，列出记忆。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine
    from .utils.helpers import truncate_text

    try:
        engine = MemoryEngine()
        memories = engine.list_memories(
            agent=args.agent,
            category=args.category,
            limit=args.limit,
        )
        engine.close()

        if not memories:
            print("没有找到记忆。")
            return 0

        print(f"共 {len(memories)} 条记忆：\n")
        for mem in memories:
            content = truncate_text(mem["content"], 60)
            tags_str = ", ".join(mem.get("tags", []))
            tag_info = f" [{tags_str}]" if tags_str else ""
            print(
                f"  [ID:{mem['id']}] [{mem['agent']}] [{mem['category']}] "
                f"(重要性: {mem['importance']:.1f}){tag_info}"
            )
            print(f"    {content}")
            print(f"    创建: {mem['created_at']} | 更新: {mem['updated_at']}")
            print()
        return 0
    except Exception as e:
        print(f"列出记忆失败: {e}", file=sys.stderr)
        return 1


def cmd_delete(args: argparse.Namespace) -> int:
    """执行 delete 命令，删除一条记忆。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine

    try:
        engine = MemoryEngine()
        success = engine.delete_memory(args.id)
        engine.close()

        if success:
            print(f"记忆 ID:{args.id} 已删除。")
            return 0
        else:
            print(f"记忆 ID:{args.id} 不存在。", file=sys.stderr)
            return 1
    except Exception as e:
        print(f"删除记忆失败: {e}", file=sys.stderr)
        return 1


def cmd_stats(args: argparse.Namespace) -> int:
    """执行 stats 命令，显示统计信息。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine

    try:
        engine = MemoryEngine()
        stats = engine.get_stats()
        engine.close()

        print("=" * 50)
        print("  AgentMemory-Pro 记忆统计")
        print("=" * 50)
        print(f"\n  总记忆数: {stats['total']}")
        print(f"  近7天新增: {stats['recent_count']}")

        if stats["by_agent"]:
            print("\n  按 Agent 统计:")
            for agent, count in stats["by_agent"].items():
                print(f"    {agent}: {count}")

        if stats["by_category"]:
            print("\n  按分类统计:")
            for cat, count in stats["by_category"].items():
                print(f"    {cat}: {count}")

        idx = stats.get("index_stats", {})
        if idx:
            print(f"\n  搜索索引:")
            print(f"    文档数: {idx.get('num_docs', 0)}")
            print(f"    索引词数: {idx.get('num_terms', 0)}")

        print()
        return 0
    except Exception as e:
        print(f"获取统计信息失败: {e}", file=sys.stderr)
        return 1


def cmd_inject(args: argparse.Namespace) -> int:
    """执行 inject 命令，注入记忆到 Agent 配置。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .agents import get_adapter
    from .core.memory import MemoryEngine

    try:
        engine = MemoryEngine()
        adapter = get_adapter(args.agent)

        memories = engine.inject_memories(
            agent_name=args.agent,
            limit=args.limit,
        )
        engine.close()

        if not memories:
            print(f"Agent '{args.agent}' 没有可注入的记忆。")
            return 0

        content = adapter.inject_memory(memories)

        if args.output:
            # 确保目录存在
            output_dir = os.path.dirname(args.output)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"记忆已注入到: {args.output}")
        else:
            print(content)

        return 0
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"注入记忆失败: {e}", file=sys.stderr)
        return 1


def cmd_export(args: argparse.Namespace) -> int:
    """执行 export 命令，导出记忆。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine

    try:
        engine = MemoryEngine()
        json_str = engine.export_memories(
            output_path=args.output,
            agent=args.agent,
        )
        engine.close()

        if args.output:
            print(f"记忆已导出到: {args.output}")
        else:
            print(json_str)

        return 0
    except Exception as e:
        print(f"导出记忆失败: {e}", file=sys.stderr)
        return 1


def cmd_import(args: argparse.Namespace) -> int:
    """执行 import 命令，导入记忆。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    from .core.memory import MemoryEngine

    try:
        engine = MemoryEngine()
        imported, skipped = engine.import_memories(args.file)
        engine.close()

        print(f"导入完成: 成功 {imported} 条，跳过 {skipped} 条。")
        return 0
    except FileNotFoundError:
        print(f"文件不存在: {args.file}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"导入记忆失败: {e}", file=sys.stderr)
        return 1


def cmd_dashboard(args: argparse.Namespace) -> int:
    """执行 dashboard 命令，打开 TUI 管理面板。

    Args:
        args: 命令行参数。

    Returns:
        退出码。
    """
    try:
        from .tui.dashboard import Dashboard

        dashboard = Dashboard()
        dashboard.run()
        return 0
    except ImportError:
        print("TUI 面板需要 curses 库支持，请确保在支持的终端中运行。", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"TUI 面板启动失败: {e}", file=sys.stderr)
        return 1


def main(argv: Optional[List[str]] = None) -> int:
    """CLI 主入口函数。

    Args:
        argv: 命令行参数列表。如果为 None，使用 sys.argv。

    Returns:
        退出码。
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    # 命令分发
    command_map = {
        "init": cmd_init,
        "add": cmd_add,
        "search": cmd_search,
        "list": cmd_list,
        "delete": cmd_delete,
        "stats": cmd_stats,
        "inject": cmd_inject,
        "export": cmd_export,
        "import": cmd_import,
        "dashboard": cmd_dashboard,
    }

    handler = command_map.get(args.command)
    if handler:
        return handler(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
