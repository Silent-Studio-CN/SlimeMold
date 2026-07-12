from collections import deque
from typing import List, Tuple, Optional, Dict, Any
import random
import warnings

from .exceptions import InvalidParameterError, OutOfBoundsError, BlockedCellError
from .exceptions import localizer

Grid = List[List[int]]
Point = Tuple[int, int]
Path = List[Point]

try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    _HAS_NUMPY = False


class SlimeMold:
    """BFS 气味扩散 + 加权概率爬行，二维网格路径规划。"""

    _LARGE_MAP_THRESHOLD = 250_000

    def __init__(self, grid: Grid) -> None:
        """grid: 二维数组，0=可通行，1=障碍物。"""
        if not grid or not all(len(row) == len(grid[0]) for row in grid):
            raise ValueError("grid 不能为空，且所有行长度必须相等")
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0

        if self.rows * self.cols > self._LARGE_MAP_THRESHOLD and not _HAS_NUMPY:
            warnings.warn(
                f"地图 {self.rows}×{self.cols} 较大，建议 pip install slimemold[numpy] 以获得更好性能。"
            )

        self._cached_goal: Optional[Point] = None
        self._cached_scent: Optional[List[List[int]]] = None

    # ── 入参校验 ──

    def _validate_point(self, p: Point, label: str) -> None:
        if not isinstance(p, (tuple, list)):
            raise InvalidParameterError(
                localizer.get(f"invalid_{label}_type", expected="tuple or list", got=type(p).__name__)
            )
        if len(p) != 2:
            raise InvalidParameterError(
                localizer.get(f"invalid_{label}_length", expected=2, got=len(p))
            )
        r, c = p
        if not isinstance(r, int) or not isinstance(c, int):
            raise InvalidParameterError(
                localizer.get(f"invalid_{label}_coords_type", got=f"({type(r).__name__}, {type(c).__name__})")
            )
        if not self._in_bounds(r, c):
            raise OutOfBoundsError(
                localizer.get(f"invalid_{label}_out_of_bounds", row=r, col=c, max_row=self.rows - 1, max_col=self.cols - 1)
            )
        if not self._is_free(r, c):
            raise BlockedCellError(
                localizer.get(f"invalid_{label}_blocked", row=r, col=c)
            )

    # ── 内部工具 ──

    def _in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols

    def _is_free(self, r: int, c: int) -> bool:
        return self._in_bounds(r, c) and self.grid[r][c] == 0

    # ── 气味扩散（带缓存） ──

    def _diffuse(self, goal: Point) -> List[List[int]]:
        if self._cached_goal == goal and self._cached_scent is not None:
            return self._cached_scent

        scent = [[-1] * self.cols for _ in range(self.rows)]
        if not self._is_free(*goal):
            self._cached_goal = goal
            self._cached_scent = scent
            return scent

        q = deque([goal])
        scent[goal[0]][goal[1]] = 0
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]

        while q:
            r, c = q.popleft()
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if self._is_free(nr, nc) and scent[nr][nc] == -1:
                    scent[nr][nc] = scent[r][c] + 1
                    q.append((nr, nc))

        self._cached_goal = goal
        self._cached_scent = scent
        return scent

    # ── 爬行 ──

    def _crawl(self, start: Point, scent: List[List[int]],
               strategy: str = "optimal", exploration_rate: float = 0.15) -> Optional[Path]:
        if not self._is_free(*start) or scent[start[0]][start[1]] == -1:
            return None

        path = [start]
        r, c = start
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        max_steps = self.rows * self.cols * 2

        for _ in range(max_steps):
            if scent[r][c] == 0:
                return path

            candidates = []
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if self._is_free(nr, nc) and scent[nr][nc] != -1 and scent[nr][nc] < scent[r][c]:
                    candidates.append((nr, nc, scent[nr][nc]))

            if not candidates:
                return None

            if strategy == "shortest":
                best = min(candidates, key=lambda x: x[2])
                r, c = best[0], best[1]
            else:
                weights = []
                for nr, nc, val in candidates:
                    greedy_w = 1.0 / (val + 1)
                    noise_w = random.random() * exploration_rate
                    weights.append(greedy_w + noise_w)

                total = sum(weights)
                probs = [w / total for w in weights]
                idx = random.choices(range(len(candidates)), weights=probs, k=1)[0]
                r, c = candidates[idx][0], candidates[idx][1]

            path.append((r, c))

        return None

    # ── 对外接口 ──

    def find_path(self, start: Point, goal: Point,
                  strategy: str = "optimal",
                  exploration_rate: float = 0.15) -> Path:
        """
        start: 起点 (row, col)
        goal:  终点 (row, col)
        strategy: 'optimal'（默认）| 'shortest'
        exploration_rate: 探索强度 0.0~1.0，仅 optimal 生效。默认 0.15。
        return: 路径列表，找不到返回空列表 []
        """
        if not isinstance(start, (tuple, list)):
            raise InvalidParameterError(
                localizer.get("invalid_param_type", param="start", expected="tuple or list", got=type(start).__name__)
            )
        if not isinstance(goal, (tuple, list)):
            raise InvalidParameterError(
                localizer.get("invalid_param_type", param="goal", expected="tuple or list", got=type(goal).__name__)
            )

        self._validate_point(start, "start")
        self._validate_point(goal, "goal")

        if strategy not in ("shortest", "optimal"):
            raise InvalidParameterError(
                localizer.get("invalid_strategy", got=strategy)
            )

        if not 0.0 <= exploration_rate <= 1.0:
            raise InvalidParameterError(
                localizer.get("invalid_exploration_rate", got=exploration_rate)
            )

        if strategy == "shortest":
            exploration_rate = 0.0

        scent = self._diffuse(goal)
        path = self._crawl(start, scent, strategy=strategy, exploration_rate=exploration_rate)
        return path if path else []

    def get_path_data(self, start: Point, goal: Point,
                      strategy: str = "optimal",
                      exploration_rate: float = 0.15) -> Dict[str, Any]:
        """
        返回路径规划的完整中间数据，供用户自行渲染。

        return: {
            "grid": 原始地图,
            "scent": 气味梯度场,
            "path": 路径列表,
            "start": 起点,
            "goal": 终点,
            "strategy": 策略,
            "exploration_rate": 探索率,
            "steps": 路径步数 (不含起点),
        }
        """
        path = self.find_path(start, goal, strategy=strategy, exploration_rate=exploration_rate)
        scent = self._cached_scent if self._cached_goal == goal else self._diffuse(goal)

        return {
            "grid": self.grid,
            "scent": scent,
            "path": path,
            "start": start,
            "goal": goal,
            "strategy": strategy,
            "exploration_rate": exploration_rate if strategy == "optimal" else 0.0,
            "steps": len(path) - 1 if path else 0,
        }

    # ── 可视化（延迟导入） ──

    def window(self, **kwargs) -> None:
        """
        打开 Qt 可视化窗口。首次调用时才加载 PySide6。

        未安装 PySide6 时抛出友好提示。
        """
        try:
            from .utils.visualizer import window as _window
        except ImportError:
            raise ImportError(
                "SlimeMold 的可视化功能需要 PySide6。\n"
                "请执行: pip install slimemold[view]"
            )
        _window(self, **kwargs)