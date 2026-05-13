# -*- coding: utf-8 -*-
"""
AgentMemory-Pro TUI 管理面板

使用标准库 curses 实现的终端管理界面，支持记忆浏览、搜索和统计查看。
"""

import curses
import curses.ascii
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..core.memory import MemoryEngine
from ..utils.helpers import truncate_text


class Dashboard:
    """TUI 管理面板。

    提供基于 curses 的终端界面，支持：
    - 记忆列表浏览（带分页）
    - 搜索过滤
    - 记忆详情查看
    - 统计信息展示
    - 终端大小变化自适应
    """

    # 颜色定义
    COLOR_HEADER = 1      # 标题栏
    COLOR_HIGHLIGHT = 2   # 高亮选中
    COLOR_TAG = 3         # 标签
    COLOR_INFO = 4        # 信息文本
    COLOR_ERROR = 5       # 错误文本
    COLOR_BORDER = 6      # 边框

    # 按键定义
    KEY_QUIT = ord("q")
    KEY_SEARCH = ord("/")
    KEY_REFRESH = ord("r")
    KEY_STATS = ord("s")
    KEY_DETAIL = ord("d")
    KEY_UP = curses.KEY_UP
    KEY_DOWN = curses.KEY_DOWN
    KEY_NPAGE = curses.KEY_NPAGE
    KEY_PPAGE = curses.KEY_PPAGE
    KEY_ESC = 27

    def __init__(self, db_path: Optional[str] = None) -> None:
        """初始化 TUI 管理面板。

        Args:
            db_path: 数据库文件路径。
        """
        self.engine = MemoryEngine(db_path)
        self.memories: List[Dict[str, Any]] = []
        self.filtered_memories: List[Dict[str, Any]] = []
        self.current_index = 0
        self.page_offset = 0
        self.search_query = ""
        self.show_stats = False
        self.show_detail = False
        self.detail_memory: Optional[Dict[str, Any]] = None
        self.status_message = ""
        self.status_message_time: Optional[datetime] = None

    def run(self) -> None:
        """启动 TUI 管理面板。"""
        try:
            curses.wrapper(self._run)
        except Exception as e:
            # curses.wrapper 外的异常处理
            print(f"TUI 错误: {e}")
        finally:
            self.engine.close()

    def _run(self, stdscr: Any) -> None:
        """TUI 主循环。

        Args:
            stdscr: curses 标准屏幕。
        """
        self.stdscr = stdscr
        self._init_colors()
        self._refresh_memories()
        self._set_status("按 / 搜索 | d 查看详情 | s 统计 | r 刷新 | q 退出")

        while True:
            self._draw()
            key = self.stdscr.getch()

            if key == self.KEY_QUIT or key == self.KEY_ESC:
                if self.show_detail:
                    self.show_detail = False
                    self.detail_memory = None
                elif self.show_stats:
                    self.show_stats = False
                else:
                    break
            elif key == self.KEY_UP:
                self._move_cursor(-1)
            elif key == self.KEY_DOWN:
                self._move_cursor(1)
            elif key == self.KEY_NPAGE:
                self._page_down()
            elif key == self.KEY_PPAGE:
                self._page_up()
            elif key == self.KEY_SEARCH:
                self._start_search()
            elif key == self.KEY_REFRESH:
                self._refresh_memories()
                self._set_status("记忆列表已刷新")
            elif key == self.KEY_STATS:
                self.show_stats = not self.show_stats
                self.show_detail = False
            elif key == self.KEY_DETAIL:
                self._show_detail()

    def _init_colors(self) -> None:
        """初始化 curses 颜色。"""
        curses.start_color()
        curses.use_default_colors()

        # 定义颜色对
        curses.init_pair(self.COLOR_HEADER, curses.COLOR_WHITE, curses.COLOR_BLUE)
        curses.init_pair(self.COLOR_HIGHLIGHT, curses.COLOR_BLACK, curses.COLOR_CYAN)
        curses.init_pair(self.COLOR_TAG, curses.COLOR_YELLOW, -1)
        curses.init_pair(self.COLOR_INFO, curses.COLOR_GREEN, -1)
        curses.init_pair(self.COLOR_ERROR, curses.COLOR_RED, -1)
        curses.init_pair(self.COLOR_BORDER, curses.COLOR_WHITE, -1)

    def _refresh_memories(self) -> None:
        """从数据库刷新记忆列表。"""
        self.memories = self.engine.list_memories(limit=1000)
        self.filtered_memories = list(self.memories)
        self.current_index = 0
        self.page_offset = 0

    def _move_cursor(self, direction: int) -> None:
        """移动光标位置。

        Args:
            direction: 移动方向，-1 向上，1 向下。
        """
        if self.show_detail or self.show_stats:
            return

        new_index = self.current_index + direction
        if 0 <= new_index < len(self.filtered_memories):
            self.current_index = new_index
            self._adjust_page()

    def _adjust_page(self) -> None:
        """调整页面偏移，确保当前选中项可见。"""
        max_y, _ = self.stdscr.getmaxyx()
        # 可用行数（减去头部、状态栏等）
        available_lines = max_y - 5

        if self.current_index < self.page_offset:
            self.page_offset = self.current_index
        elif self.current_index >= self.page_offset + available_lines:
            self.page_offset = self.current_index - available_lines + 1

    def _page_down(self) -> None:
        """向下翻页。"""
        if self.show_detail or self.show_stats:
            return

        max_y, _ = self.stdscr.getmaxyx()
        available_lines = max_y - 5
        self.page_offset += available_lines
        max_offset = max(0, len(self.filtered_memories) - available_lines)
        self.page_offset = min(self.page_offset, max_offset)
        self.current_index = min(
            self.current_index + available_lines,
            len(self.filtered_memories) - 1,
        )

    def _page_up(self) -> None:
        """向上翻页。"""
        if self.show_detail or self.show_stats:
            return

        max_y, _ = self.stdscr.getmaxyx()
        available_lines = max_y - 5
        self.page_offset -= available_lines
        self.page_offset = max(0, self.page_offset)
        self.current_index = max(
            self.current_index - available_lines,
            0,
        )

    def _start_search(self) -> None:
        """启动搜索模式。"""
        if self.show_detail or self.show_stats:
            return

        self.stdscr.move(0, 0)
        self.stdscr.clrtoeol()
        self.stdscr.addstr(0, 0, "搜索: ", curses.color_pair(self.COLOR_INFO))
        self.stdscr.refresh()

        curses.echo()
        search_str = self.stdscr.getstr(1, 0, 60)
        curses.noecho()

        try:
            query = search_str.decode("utf-8").strip()
        except (UnicodeDecodeError, AttributeError):
            query = ""

        if query:
            self.search_query = query
            # 使用搜索引擎进行搜索
            results = self.engine.search_memories(query=query, limit=100)
            if results:
                # 获取完整的记忆数据
                result_ids = {r["id"] for r in results}
                self.filtered_memories = [
                    m for m in self.memories if m["id"] in result_ids
                ]
                # 按搜索分数排序
                score_map = {r["id"]: r["score"] for r in results}
                self.filtered_memories.sort(
                    key=lambda m: score_map.get(m["id"], 0), reverse=True
                )
                self._set_status(f"搜索 '{query}' 找到 {len(self.filtered_memories)} 条结果")
            else:
                self.filtered_memories = []
                self._set_status(f"搜索 '{query}' 未找到结果")
            self.current_index = 0
            self.page_offset = 0
        else:
            self.search_query = ""
            self.filtered_memories = list(self.memories)
            self._set_status("已清除搜索")

    def _show_detail(self) -> None:
        """显示选中记忆的详情。"""
        if not self.filtered_memories:
            return

        if self.show_detail:
            self.show_detail = False
            self.detail_memory = None
            return

        mem = self.filtered_memories[self.current_index]
        self.detail_memory = self.engine.get_memory(mem["id"])
        self.show_detail = True

    def _set_status(self, message: str) -> None:
        """设置状态栏消息。

        Args:
            message: 状态消息文本。
        """
        self.status_message = message
        self.status_message_time = datetime.now()

    def _draw(self) -> None:
        """绘制整个界面。"""
        self.stdscr.clear()
        max_y, max_x = self.stdscr.getmaxyx()

        if self.show_detail and self.detail_memory:
            self._draw_detail(max_y, max_x)
        elif self.show_stats:
            self._draw_stats(max_y, max_x)
        else:
            self._draw_list(max_y, max_x)

        self._draw_status_bar(max_y, max_x)
        self.stdscr.refresh()

    def _draw_header(self, max_x: int) -> None:
        """绘制头部标题栏。

        Args:
            max_x: 终端最大列数。
        """
        title = " AgentMemory-Pro - 记忆管理面板"
        try:
            self.stdscr.addstr(
                0, 0, title.ljust(max_x), curses.color_pair(self.COLOR_HEADER)
            )
        except curses.error:
            pass

    def _draw_list(self, max_y: int, max_x: int) -> None:
        """绘制记忆列表视图。

        Args:
            max_y: 终端最大行数。
            max_x: 终端最大列数。
        """
        self._draw_header(max_x)

        # 搜索提示
        if self.search_query:
            search_info = f" 搜索: {self.search_query} ({len(self.filtered_memories)} 条结果)"
            try:
                self.stdscr.addstr(
                    1, 0, search_info.ljust(max_x), curses.color_pair(self.COLOR_TAG)
                )
            except curses.error:
                pass

        # 列表区域
        available_lines = max_y - 4  # 头部 + 搜索 + 状态栏
        start_line = 2 if self.search_query else 1

        if not self.filtered_memories:
            msg = " 暂无记忆数据。按 a 添加记忆，或按 r 刷新。"
            try:
                self.stdscr.addstr(start_line + 2, 2, msg)
            except curses.error:
                pass
            return

        end_index = min(
            self.page_offset + available_lines,
            len(self.filtered_memories),
        )

        for i in range(self.page_offset, end_index):
            mem = self.filtered_memories[i]
            line_num = start_line + (i - self.page_offset)

            if line_num >= max_y - 2:
                break

            # 选中高亮
            if i == self.current_index:
                try:
                    self.stdscr.addstr(
                        line_num, 0, " " * max_x,
                        curses.color_pair(self.COLOR_HIGHLIGHT),
                    )
                except curses.error:
                    pass

            # 格式化行内容
            content = truncate_text(mem["content"], max_x - 40)
            tags = ", ".join(mem.get("tags", []))
            tag_str = truncate_text(tags, 15) if tags else ""
            importance = f"{mem['importance']:.1f}"

            line = f" [{mem['id']:>3}] [{mem['agent']:<10}] [{mem['category']:<8}] "
            line += f"[{importance:>4}] {content}"
            if tag_str:
                line = line[: max_x - len(tag_str) - 4] + f" [{tag_str}]"

            # 确保行不超出屏幕
            line = truncate_text(line, max_x - 1)

            try:
                if i == self.current_index:
                    self.stdscr.addstr(
                        line_num, 0, line,
                        curses.color_pair(self.COLOR_HIGHLIGHT),
                    )
                else:
                    self.stdscr.addstr(line_num, 0, line)
            except curses.error:
                pass

    def _draw_detail(self, max_y: int, max_x: int) -> None:
        """绘制记忆详情视图。

        Args:
            max_y: 终端最大行数。
            max_x: 终端最大列数。
        """
        if not self.detail_memory:
            return

        mem = self.detail_memory
        self._draw_header(max_x)

        lines = [
            "",
            f"  ID:          {mem['id']}",
            f"  Agent:       {mem['agent']}",
            f"  分类:        {mem['category']}",
            f"  重要性:      {mem['importance']:.2f}",
            f"  访问次数:    {mem['access_count']}",
            f"  创建时间:    {mem['created_at']}",
            f"  更新时间:    {mem['updated_at']}",
            "",
            "  标签:",
        ]

        tags = mem.get("tags", [])
        if tags:
            for tag in tags:
                lines.append(f"    - {tag}")
        else:
            lines.append("    (无)")

        lines.append("")
        lines.append("  内容:")
        lines.append("  " + "-" * (max_x - 4))

        # 内容可能很长，需要换行显示
        content = mem.get("content", "")
        content_lines = self._wrap_text(content, max_x - 6)
        for cl in content_lines:
            lines.append(f"  {cl}")

        lines.append("")
        lines.append("  " + "-" * (max_x - 4))
        lines.append("  按 q 或 Esc 返回列表")

        for i, line in enumerate(lines):
            if i >= max_y - 2:
                break
            try:
                self.stdscr.addstr(i + 1, 0, line[:max_x - 1])
            except curses.error:
                pass

    def _draw_stats(self, max_y: int, max_x: int) -> None:
        """绘制统计信息视图。

        Args:
            max_y: 终端最大行数。
            max_x: 终端最大列数。
        """
        self._draw_header(max_x)

        try:
            stats = self.engine.get_stats()
        except Exception:
            stats = {"total": 0, "by_agent": {}, "by_category": {}, "recent_count": 0}

        lines = [
            "",
            f"  总记忆数:     {stats['total']}",
            f"  近7天新增:    {stats['recent_count']}",
            "",
            "  按 Agent 统计:",
        ]

        by_agent = stats.get("by_agent", {})
        if by_agent:
            for agent, count in sorted(by_agent.items()):
                lines.append(f"    {agent:<20} {count:>5} 条")
        else:
            lines.append("    (无数据)")

        lines.append("")
        lines.append("  按分类统计:")

        by_category = stats.get("by_category", {})
        if by_category:
            for cat, count in sorted(by_category.items()):
                lines.append(f"    {cat:<20} {count:>5} 条")
        else:
            lines.append("    (无数据)")

        lines.append("")
        lines.append("  按 q 或 Esc 返回列表")

        for i, line in enumerate(lines):
            if i >= max_y - 2:
                break
            try:
                self.stdscr.addstr(i + 1, 0, line[:max_x - 1])
            except curses.error:
                pass

    def _draw_status_bar(self, max_y: int, max_x: int) -> None:
        """绘制底部状态栏。

        Args:
            max_y: 终端最大行数。
            max_x: 终端最大列数。
        """
        status_y = max_y - 1
        status = self.status_message or "就绪"

        try:
            self.stdscr.addstr(
                status_y, 0, status.ljust(max_x),
                curses.color_pair(self.COLOR_INFO),
            )
        except curses.error:
            pass

    def _wrap_text(self, text: str, width: int) -> List[str]:
        """将长文本按指定宽度换行。

        支持中文和英文混合文本的换行处理。

        Args:
            text: 原始文本。
            width: 每行最大宽度。

        Returns:
            换行后的文本行列表。
        """
        if width <= 0:
            return [text]

        lines = []
        current_line = ""

        for char in text:
            # 计算字符显示宽度（中文占2列，英文占1列）
            char_width = 2 if ord(char) > 127 else 1
            line_width = sum(
                2 if ord(c) > 127 else 1 for c in current_line
            )

            if char == "\n":
                lines.append(current_line)
                current_line = ""
                continue

            if line_width + char_width > width:
                lines.append(current_line)
                current_line = char
            else:
                current_line += char

        if current_line:
            lines.append(current_line)

        return lines if lines else [""]
