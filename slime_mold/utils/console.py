"""
控制台输出格式化。支持: plain / json / rich
所有文本通过 exceptions.localizer 多语言加载。
"""
import json
import sys
import os

from ..exceptions.localizer import localizer


def _supports_color() -> bool:
    if os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            kernel32.GetConsoleMode(handle, ctypes.byref(mode))
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)
            return True
        except Exception:
            return False
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


class Console:
    """多格式控制台输出器。所有文本走 lang 文件。"""

    _COLORS = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "cyan": "\033[96m",
        "white": "\033[97m",
        "reset": "\033[0m",
        "bold": "\033[1m",
    }

    def __init__(self, fmt: str = "plain"):
        if fmt not in ("plain", "json", "rich"):
            raise ValueError(f"fmt 必须是 'plain' / 'json' / 'rich'，收到: {fmt}")
        self.fmt = fmt
        self._use_color = _supports_color() if fmt == "rich" else False

    def step(self, index: int, total: int, pos: tuple, remaining: int) -> None:
        r, c = pos
        if self.fmt == "json":
            print(json.dumps({
                "step": index,
                "total": total,
                "row": r,
                "col": c,
                "remaining": remaining,
            }))
        elif self.fmt == "rich" and self._use_color:
            bar = self._progress_bar(index, total)
            line = localizer.get("console_rich_step",
                                 index=index, total=total,
                                 row=r, col=c,
                                 remaining=remaining,
                                 bar=bar)
            print(line)
        else:
            print(localizer.get("console_step",
                                index=index, total=total,
                                row=r, col=c,
                                remaining=remaining))

    def start(self, start: tuple, goal: tuple, strategy: str, total: int) -> None:
        if self.fmt == "json":
            print(json.dumps({
                "event": "start",
                "start": list(start),
                "goal": list(goal),
                "strategy": strategy,
                "total_steps": total,
            }))
        elif self.fmt == "rich" and self._use_color:
            line = localizer.get("console_start",
                                 s_row=start[0], s_col=start[1],
                                 g_row=goal[0], g_col=goal[1],
                                 strategy=strategy, total=total)
            sep = localizer.get("console_separator")
            print(f"\n{line}")
            print(f"  {sep}")
        else:
            line = localizer.get("console_plain_start",
                                 start=str(start), goal=str(goal),
                                 strategy=strategy, total=total)
            sep = localizer.get("console_separator")
            print(f"\n{line}")
            print(sep)

    def done(self, total: int, strategy: str) -> None:
        if self.fmt == "json":
            print(json.dumps({"event": "done", "steps": total, "strategy": strategy}))
        elif self.fmt == "rich" and self._use_color:
            sep = localizer.get("console_separator")
            line = localizer.get("console_rich_done", total=total, strategy=strategy)
            print(f"  {sep}")
            print(f"{line}\n")
        else:
            line = localizer.get("console_plain_done", total=total, strategy=strategy)
            print(f"\n{line}\n")

    def no_path(self) -> None:
        if self.fmt == "json":
            print(json.dumps({"event": "no_path"}))
        elif self.fmt == "rich" and self._use_color:
            line = localizer.get("console_rich_no_path")
            print(f"  {line}\n")
        else:
            print(f"  {localizer.get('console_no_path')}\n")

    @staticmethod
    def _progress_bar(current: int, total: int, width: int = 20) -> str:
        filled = int(width * current / total)
        return "█" * filled + "░" * (width - filled)


def get_console(fmt: str = "plain") -> Console:
    return Console(fmt)