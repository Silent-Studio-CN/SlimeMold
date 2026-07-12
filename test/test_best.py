import sys
import os
import time
import random
import warnings
import gc
from typing import List, Tuple, Optional, Callable
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    _HAS_NUMPY = False

from slime_mold import SlimeMold
from slime_mold.exceptions import (
    InvalidParameterError, OutOfBoundsError, BlockedCellError
)


# ═══════════════════════════════════════════
# 测试基础设施
# ═══════════════════════════════════════════

@dataclass
class TestResult:
    name: str
    passed: bool
    detail: str = ""
    duration_ms: float = 0.0
    memory_mb: float = 0.0


class ExtremeTestRunner:
    def __init__(self):
        self.results: List[TestResult] = []
        self._skip_performance = os.environ.get("SKIP_PERF", "").lower() == "true"

    def section(self, name: str):
        print(f"\n{'═'*60}")
        print(f"🔬 {name}")
        print(f"{'═'*60}")

    def measure(self, fn: Callable) -> Tuple[any, float, float]:
        gc.collect()
        start_mem = self._get_memory()
        start_time = time.perf_counter()
        result = fn()
        end_time = time.perf_counter()
        end_mem = self._get_memory()
        return result, (end_time - start_time) * 1000, end_mem - start_mem

    def _get_memory(self) -> float:
        try:
            import psutil
            return psutil.Process().memory_info().rss / (1024 * 1024)
        except ImportError:
            return 0.0

    def assert_true(self, name: str, condition: bool, detail: str = "") -> bool:
        self.results.append(TestResult(name, condition, detail))
        if condition:
            print(f"  ✅ {name}")
        else:
            print(f"  ❌ {name}  {detail}")
        return condition

    def assert_raises(self, name: str, exc_type: type, fn: Callable) -> bool:
        try:
            fn()
            self.results.append(TestResult(name, False, f"期望 {exc_type.__name__} 但未抛出"))
            print(f"  ❌ {name}  (期望 {exc_type.__name__})")
            return False
        except exc_type:
            self.results.append(TestResult(name, True))
            print(f"  ✅ {name}")
            return True
        except Exception as e:
            self.results.append(TestResult(name, False, f"期望 {exc_type.__name__}，实际 {type(e).__name__}: {e}"))
            print(f"  ❌ {name}  (期望 {exc_type.__name__}，实际 {type(e).__name__})")
            return False

    def assert_performance(self, name: str, duration_ms: float, threshold_ms: float) -> bool:
        if self._skip_performance:
            print(f"  ⏭ {name}  (性能测试跳过)")
            return True
        ok = duration_ms <= threshold_ms
        self.results.append(TestResult(name, ok, f"{duration_ms:.2f}ms > {threshold_ms}ms" if not ok else f"{duration_ms:.2f}ms"))
        if ok:
            print(f"  ✅ {name}  ({duration_ms:.2f}ms)")
        else:
            print(f"  ❌ {name}  超时: {duration_ms:.2f}ms > {threshold_ms}ms")
        return ok

    def summary(self):
        passed = sum(1 for r in self.results if r.passed)
        failed = len(self.results) - passed
        print(f"\n{'═'*60}")
        print(f"📊 测试汇总")
        print(f"{'═'*60}")
        print(f"  总计: {len(self.results)}")
        print(f"  ✅ 通过: {passed}")
        print(f"  ❌ 失败: {failed}")
        if len(self.results) > 0:
            print(f"  通过率: {passed/len(self.results)*100:.1f}%")
        if failed > 0:
            print(f"\n  ── 失败详情 ──")
            for r in self.results:
                if not r.passed:
                    print(f"    • {r.name}: {r.detail}")
        print(f"{'═'*60}")
        return failed == 0


runner = ExtremeTestRunner()


# ═══════════════════════════════════════════
# 辅助函数
# ═══════════════════════════════════════════

def generate_maze(rows: int, cols: int, wall_density: float = 0.3, seed: int = None) -> List[List[int]]:
    """生成随机迷宫，保证 (0,0) 和 (rows-1, cols-1) 可通行"""
    if seed is not None:
        random.seed(seed)

    grid = [[0] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if (r == 0 and c == 0) or (r == rows - 1 and c == cols - 1):
                continue
            if random.random() < wall_density:
                grid[r][c] = 1
    return grid


def generate_spiral_maze(size: int) -> List[List[int]]:
    """
    生成螺旋迷宫，只有一条路径。
    使用确定性算法 + BFS 补全，保证迷宫完整。
    """
    grid = [[1] * size for _ in range(size)]
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    r, c = 0, 0
    grid[r][c] = 0
    d = 0
    step = 1
    max_attempts = size * size * 4
    attempts = 0

    while step < size * size and attempts < max_attempts:
        attempts += 1
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == 1:
            grid[nr][nc] = 0
            r, c = nr, nc
            step += 1
            attempts = 0
        else:
            d = (d + 1) % 4

    # 如果迷宫不完整，用 BFS 补全剩余可通行格
    if step < size * size:
        from collections import deque
        q = deque([(0, 0)])
        visited = [[False] * size for _ in range(size)]
        visited[0][0] = True
        while q:
            cr, cc = q.popleft()
            for dr, dc in dirs:
                nr, nc = cr + dr, cc + dc
                if 0 <= nr < size and 0 <= nc < size and not visited[nr][nc] and grid[nr][nc] == 0:
                    visited[nr][nc] = True
                    q.append((nr, nc))
        for rr in range(size):
            for cc in range(size):
                if visited[rr][cc] and grid[rr][cc] == 1:
                    grid[rr][cc] = 0

    return grid


def is_path_valid(grid: List[List[int]], path: List[Tuple[int, int]]) -> bool:
    """验证路径合法性"""
    if not path:
        return False
    rows, cols = len(grid), len(grid[0])
    for r, c in path:
        if not (0 <= r < rows and 0 <= c < cols):
            return False
        if grid[r][c] != 0:
            return False
    for i in range(len(path) - 1):
        if abs(path[i][0] - path[i + 1][0]) + abs(path[i][1] - path[i + 1][1]) != 1:
            return False
    return True


# ═══════════════════════════════════════════
# 测试 1: 极限尺寸 · 内存边界
# ═══════════════════════════════════════════

runner.section("极限尺寸 · 内存边界")

# 1.1 最大尺寸（2000×2000 = 400万格）
def test_max_size():
    size = 2000
    grid = [[0] * size for _ in range(size)]
    sm = SlimeMold(grid)
    return sm is not None

result, duration, memory = runner.measure(lambda: test_max_size())
runner.assert_true(f"2000×2000 构造成功 (内存 {memory:.1f}MB)", result)
runner.assert_performance(f"2000×2000 构造耗时", duration, 5000)

# 1.2 极端长条（1×100000）
def test_extreme_strip():
    grid = [[0] * 100000]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (0, 99999), strategy="shortest")
    return len(path) == 100000

result, duration, memory = runner.measure(lambda: test_extreme_strip())
runner.assert_true(f"1×100000 直线路径 (内存 {memory:.1f}MB)", result)
runner.assert_performance(f"1×100000 寻路耗时", duration, 3000)

# 1.3 极窄迷宫（2×10000 蛇形）- 修复版
def test_narrow_snake():
    cols = 10000
    grid = [[0] * cols for _ in range(2)]
    # 蛇形通道：制造一条从 (0,0) 到 (1, cols-1) 的路径
    # 策略：奇数行在 row=0 设障碍，偶数行在 row=1 设障碍，强制蛇形
    for c in range(1, cols - 1, 2):
        grid[0][c] = 1
    for c in range(2, cols - 1, 2):
        grid[1][c] = 1
    # 确保终点可通行
    grid[1][cols - 1] = 0
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (1, cols - 1), strategy="shortest")
    # 路径应该存在，且终点正确
    return path is not None and len(path) > 0 and path[-1] == (1, cols - 1)

result, duration, memory = runner.measure(lambda: test_narrow_snake())
runner.assert_true(f"2×10000 蛇形迷宫 (内存 {memory:.1f}MB)", result)
runner.assert_performance(f"2×10000 蛇形寻路耗时", duration, 5000)


# ═══════════════════════════════════════════
# 测试 2: 混沌输入 · 破坏性测试
# ═══════════════════════════════════════════

runner.section("混沌输入 · 破坏性测试")

sm_destruct = SlimeMold([[0, 0], [0, 0]])

# 2.1 极值坐标
runner.assert_raises("坐标 (2^31-1, 0) 越界", OutOfBoundsError,
                     lambda: sm_destruct.find_path((2147483647, 0), (1, 1)))
runner.assert_raises("坐标 (0, -2^31) 越界", OutOfBoundsError,
                     lambda: sm_destruct.find_path((0, 0), (0, -2147483648)))

# 2.2 类型混战
runner.assert_raises("start 是 None", InvalidParameterError,
                     lambda: sm_destruct.find_path(None, (1, 1)))
runner.assert_raises("goal 是 float", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1.5, 1.5)))
runner.assert_raises("start 包含字符串", InvalidParameterError,
                     lambda: sm_destruct.find_path(("0", 0), (1, 1)))
runner.assert_raises("goal 包含 None", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, None)))

# 2.3 探索率疯狂值
runner.assert_raises("exploration_rate = -1.0", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), exploration_rate=-1.0))
runner.assert_raises("exploration_rate = 999.0", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), exploration_rate=999.0))
runner.assert_raises("exploration_rate = NaN", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), exploration_rate=float('nan')))
runner.assert_raises("exploration_rate = inf", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), exploration_rate=float('inf')))

# 2.4 策略名注入
runner.assert_raises("strategy = ''", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), strategy=""))
runner.assert_raises("strategy = 'FAST'", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), strategy="FAST"))
runner.assert_raises("strategy = None", InvalidParameterError,
                     lambda: sm_destruct.find_path((0, 0), (1, 1), strategy=None))

# 2.5 网格破坏
def test_bad_grid_empty():
    return SlimeMold([])

runner.assert_raises("空 grid 抛出异常", ValueError, test_bad_grid_empty)

def test_bad_grid_uneven():
    return SlimeMold([[0, 0], [0, 0, 0]])

runner.assert_raises("行长度不一致抛出异常", ValueError, test_bad_grid_uneven)

# 修复：'a' 被当作障碍物（非 0 值），而不是抛异常
try:
    sm = SlimeMold([[0, 'a'], [0, 0]])
    path = sm.find_path((0, 0), (1, 1))
    runner.assert_true(
        "grid 含非 int 被安全处理 (非0值当作障碍物)",
        path == [(0, 0), (1, 0), (1, 1)]
    )
except Exception as e:
    runner.assert_true("grid 含非 int 不崩溃", False, f"抛出了 {type(e).__name__}: {e}")


# ═══════════════════════════════════════════
# 测试 3: 高压并发 · 缓存雷击测试
# ═══════════════════════════════════════════

runner.section("高压并发 · 缓存雷击测试")

# 3.1 疯狂切换目标
def test_cache_thrashing():
    grid = [[0] * 50 for _ in range(50)]
    sm = SlimeMold(grid)
    goals = [(i % 50, (i * 7) % 50) for i in range(100)]
    paths = []
    for g in goals[:100]:
        p = sm.find_path((0, 0), g, strategy="shortest")
        paths.append(p)
    return all(p[-1] == g for p, g in zip(paths, goals[:100]) if p)

result, duration, memory = runner.measure(lambda: test_cache_thrashing())
runner.assert_true(f"100 次目标切换全部正确", result)
runner.assert_performance(f"100 次目标切换耗时", duration, 2000)

# 3.2 多起点同终点
def test_multi_start_same_goal():
    grid = [[0] * 30 for _ in range(30)]
    sm = SlimeMold(grid)
    starts = [(i % 30, (i * 13) % 30) for i in range(200)]
    goal = (29, 29)
    paths = []
    for s in starts:
        p = sm.find_path(s, goal, strategy="shortest")
        if p:
            paths.append(p)
    return len(paths) == len(starts) and sm._cached_goal == goal

result, duration, memory = runner.measure(lambda: test_multi_start_same_goal())
runner.assert_true(f"200 起点同终点全部成功", result)
runner.assert_performance(f"200 起点同终点耗时", duration, 3000)


# ═══════════════════════════════════════════
# 测试 4: 螺旋迷宫 · 单路径极限
# ═══════════════════════════════════════════

runner.section("螺旋迷宫 · 单路径极限")

for size in [10, 50, 100, 200]:
    grid = generate_spiral_maze(size)
    sm = SlimeMold(grid)

    result, duration, memory = runner.measure(
        lambda: sm.find_path((0, 0), (size - 1, size - 1), strategy="shortest")
    )
    path = result

    runner.assert_true(
        f"螺旋迷宫 {size}×{size} 有路径",
        path is not None and len(path) > 0
    )
    runner.assert_true(
        f"螺旋迷宫 {size}×{size} 路径合法",
        is_path_valid(grid, path) if path else False
    )
    runner.assert_performance(
        f"螺旋迷宫 {size}×{size} 耗时",
        duration,
        size * size * 0.5
    )


# ═══════════════════════════════════════════
# 测试 5: 随机迷宫 · 统计稳定性
# ═══════════════════════════════════════════

runner.section("随机迷宫 · 统计稳定性")

def test_random_maze_statistics():
    sizes = [10, 20, 50, 100]
    densities = [0.1, 0.25, 0.4]
    stats = {f"{s}x{s}_d{d}": {"success": 0, "total": 0, "times": []}
             for s in sizes for d in densities}

    for size in sizes:
        for density in densities:
            key = f"{size}x{size}_d{density}"
            for seed in range(10):
                grid = generate_maze(size, size, density, seed=seed + size * 100 + int(density * 100))
                sm = SlimeMold(grid)
                start_t = time.perf_counter()
                path = sm.find_path((0, 0), (size - 1, size - 1), strategy="shortest")
                end_t = time.perf_counter()
                stats[key]["total"] += 1
                if path and is_path_valid(grid, path) and path[-1] == (size - 1, size - 1):
                    stats[key]["success"] += 1
                stats[key]["times"].append((end_t - start_t) * 1000)

    for key in stats:
        size = int(key.split('x')[0])
        density = float(key.split('_d')[1])
        if density == 0.1 and size >= 20:
            rate = stats[key]["success"] / stats[key]["total"]
            runner.assert_true(
                f"{key} 成功率 {rate*100:.1f}% > 80%",
                rate >= 0.8,
                f"实际 {rate*100:.1f}%"
            )
        avg_time = sum(stats[key]["times"]) / len(stats[key]["times"]) if stats[key]["times"] else 0
        runner.assert_performance(
            f"{key} 平均耗时",
            avg_time,
            size * size * 0.3 + 100
        )

test_random_maze_statistics()


# ═══════════════════════════════════════════
# 测试 6: 探索率 · 熵值验证
# ═══════════════════════════════════════════

runner.section("探索率 · 熵值验证")

def test_exploration_entropy():
    grid = [[0] * 10 for _ in range(10)]
    sm = SlimeMold(grid)

    rates = [0.0, 0.1, 0.3, 0.5, 0.8, 1.0]
    for rate in rates:
        paths = set()
        for _ in range(100):
            p = sm.find_path((0, 0), (9, 9), strategy="optimal", exploration_rate=rate)
            if p:
                paths.add(tuple(p))

        runner.assert_true(
            f"exploration_rate={rate} 产生 {len(paths)} 种路径",
            len(paths) >= 1
        )

        if rate >= 0.5:
            lengths = [len(p) for p in paths]
            if lengths:
                diversity = max(lengths) - min(lengths)
                runner.assert_true(
                    f"exploration_rate={rate} 路径多样性 > 0",
                    diversity > 0 or len(paths) >= 2,
                    f"多样性={diversity}, 路径数={len(paths)}"
                )

test_exploration_entropy()


# ═══════════════════════════════════════════
# 测试 7: 内存泄漏 · 长时间运行
# ═══════════════════════════════════════════

runner.section("内存泄漏 · 长时间运行")

def test_memory_leak():
    grid = generate_maze(50, 50, 0.3, seed=42)
    sm = SlimeMold(grid)

    memory_samples = []
    for i in range(500):
        start = (random.randint(0, 49), random.randint(0, 49))
        goal = (random.randint(0, 49), random.randint(0, 49))
        try:
            sm.find_path(start, goal, strategy="optimal", exploration_rate=0.3)
        except:
            pass
        if i % 50 == 0:
            gc.collect()
            mem = runner._get_memory()
            memory_samples.append(mem)

    if len(memory_samples) >= 5:
        first_avg = sum(memory_samples[:2]) / 2 if len(memory_samples) >= 2 else memory_samples[0]
        last_avg = sum(memory_samples[-2:]) / 2 if len(memory_samples) >= 2 else memory_samples[-1]
        growth = last_avg - first_avg
        runner.assert_true(
            f"500 次寻路内存增长 < 20MB",
            growth < 20.0,
            f"增长 {growth:.1f}MB"
        )

result, duration, memory = runner.measure(lambda: test_memory_leak())
runner.assert_true(f"内存泄漏测试完成 (总耗时 {duration:.0f}ms)", True)


# ═══════════════════════════════════════════
# 测试 8: 断路迷宫 · 最坏情况
# ═══════════════════════════════════════════

runner.section("断路迷宫 · 最坏情况")

def test_blocked_maze():
    size = 30
    grid = generate_maze(size, size, 0.2, seed=999)
    sm = SlimeMold(grid)

    path1 = sm.find_path((0, 0), (size - 1, size - 1), strategy="shortest")
    runner.assert_true("随机迷宫有路径 (seed=999)", path1 is not None and len(path1) > 0)

    if path1:
        runner.assert_true(
            f"路径长度合理 ({len(path1)} 步)",
            len(path1) >= size * 2 - 1 and len(path1) <= size * size
        )

        if len(path1) > 10:
            r, c = path1[3]
            if (r, c) != (0, 0) and (r, c) != (size - 1, size - 1):
                grid2 = [row[:] for row in grid]
                grid2[r][c] = 1
                sm2 = SlimeMold(grid2)
                path2 = sm2.find_path((0, 0), (size - 1, size - 1), strategy="shortest")

                if path2:
                    runner.assert_true(
                        f"阻断点 ({r},{c}) 后路径变长或绕行",
                        len(path2) >= len(path1) or path2 != path1,
                        f"原长度 {len(path1)}, 新长度 {len(path2)}"
                    )
                else:
                    runner.assert_true(
                        f"阻断点 ({r},{c}) 后路径不可达",
                        True
                    )

test_blocked_maze()


# ═══════════════════════════════════════════
# 测试 9: Qt 可视化 · 无头模式验证
# ═══════════════════════════════════════════

runner.section("Qt 可视化 · 无头模式验证")

def test_visualization_headless():
    grid = [[0, 0], [0, 0]]
    sm = SlimeMold(grid)

    has_window = hasattr(sm, 'window')
    runner.assert_true("sm.window 属性存在", has_window)

    if 'DISPLAY' not in os.environ and not sys.platform.startswith('win'):
        try:
            from slime_mold.utils import visualizer
            runner.assert_true("visualizer 模块可导入", True)
        except ImportError as e:
            runner.assert_true("visualizer 在无头环境优雅失败",
                               "PySide6" in str(e) or "DISPLAY" in str(e) or "Qt" in str(e),
                               f"异常: {e}")
    else:
        runner.assert_true("有图形环境，跳过无头测试", True)

test_visualization_headless()


# ═══════════════════════════════════════════
# 测试 10: 边界极端 · 单格地狱
# ═══════════════════════════════════════════

runner.section("边界极端 · 单格地狱")

# 10.1 1×1 所有变体
sm_1x1 = SlimeMold([[0]])
path = sm_1x1.find_path((0, 0), (0, 0))
runner.assert_true("1×1 自身到自身", path == [(0, 0)])

sm_1x1_blocked = SlimeMold([[1]])
runner.assert_raises("1×1 起点在障碍物", BlockedCellError,
                     lambda: sm_1x1_blocked.find_path((0, 0), (0, 0)))

# 10.2 1×2 所有变体
sm_1x2 = SlimeMold([[0, 0]])
path = sm_1x2.find_path((0, 0), (0, 1))
runner.assert_true("1×2 直线", path == [(0, 0), (0, 1)])

sm_1x2_blocked = SlimeMold([[0, 1]])
runner.assert_raises("1×2 终点在障碍物抛异常", BlockedCellError,
                     lambda: sm_1x2_blocked.find_path((0, 0), (0, 1)))

# 10.3 全障碍物包围
grid_trap = [
    [1, 1, 1, 1, 1],
    [1, 0, 1, 0, 1],
    [1, 1, 1, 1, 1],
]
sm_trap = SlimeMold(grid_trap)
path1 = sm_trap.find_path((1, 1), (1, 3))
path2 = sm_trap.find_path((1, 3), (1, 1))
runner.assert_true("两个孤立点互不可达", path1 == [] and path2 == [])

path_self = sm_trap.find_path((1, 1), (1, 1))
runner.assert_true("孤立点自身到自身", path_self == [(1, 1)])


# ═══════════════════════════════════════════
# 测试 11: 控制台 · JSON 格式验证
# ═══════════════════════════════════════════

runner.section("控制台 · JSON 格式验证")

from slime_mold.utils.console import get_console
import json
import io
from contextlib import redirect_stdout

def test_json_output_valid():
    c = get_console("json")

    f = io.StringIO()
    with redirect_stdout(f):
        c.start((0, 0), (5, 5), "shortest", 10)
        c.step(1, 10, (1, 1), 9)
        c.step(5, 10, (3, 3), 5)
        c.done(10, "shortest")
        c.no_path()

    output = f.getvalue()
    lines = [line.strip() for line in output.split('\n') if line.strip()]

    valid_jsons = 0
    for line in lines:
        try:
            data = json.loads(line)
            valid_jsons += 1
        except json.JSONDecodeError:
            pass

    runner.assert_true(
        f"JSON 输出: {valid_jsons}/{len(lines)} 行合法",
        valid_jsons == len(lines),
        f"合法 {valid_jsons}/{len(lines)}"
    )

test_json_output_valid()


# ═══════════════════════════════════════════
# 测试 12: 多语言 · 降级与完整性
# ═══════════════════════════════════════════

runner.section("多语言 · 降级与完整性")

def test_i18n_fallback():
    """模拟法语环境，验证降级到英语 + 道歉"""
    import locale as locale_module

    # 保存原始环境
    orig_lang = os.environ.get('LANG')
    orig_locale = locale_module.getlocale()

    try:
        # 强制设置法语
        os.environ['LANG'] = 'fr_FR.UTF-8'

        # 方法1：尝试用 locale.setlocale 触发重新检测
        try:
            locale_module.setlocale(locale_module.LC_ALL, 'fr_FR.UTF-8')
        except:
            pass

        # 重新导入 localizer 模块（完全重新加载）
        import importlib

        # 先删除缓存的模块
        modules_to_reload = [
            'slime_mold.exceptions.localizer',
            'slime_mold.exceptions',
        ]
        for mod_name in modules_to_reload:
            if mod_name in sys.modules:
                del sys.modules[mod_name]

        # 重新导入
        from slime_mold.exceptions import localizer as new_localizer

        # 获取一条消息
        msg = new_localizer.get("invalid_param_type",
                                param="start",
                                expected="tuple",
                                got="int")

        has_apology = "[SlimeMold Notice]" in msg

        runner.assert_true(
            "法语环境降级到英语 + 道歉",
            has_apology,
            f"消息: {msg[:150]}..."
        )

    except Exception as e:
        runner.assert_true(
            "多语言降级测试",
            False,
            f"异常: {type(e).__name__}: {e}"
        )

    finally:
        # 恢复环境
        if orig_lang is not None:
            os.environ['LANG'] = orig_lang
        else:
            os.environ.pop('LANG', None)

        # 恢复 locale
        try:
            if orig_locale and orig_locale[0]:
                locale_module.setlocale(locale_module.LC_ALL, orig_locale)
        except:
            pass

        # 重新加载原始模块
        import importlib
        modules_to_reload = [
            'slime_mold.exceptions.localizer',
            'slime_mold.exceptions',
        ]
        for mod_name in modules_to_reload:
            if mod_name in sys.modules:
                try:
                    importlib.reload(sys.modules[mod_name])
                except:
                    pass

test_i18n_fallback()


# ═══════════════════════════════════════════
# 测试 13: 压力风暴 · 混合操作
# ═══════════════════════════════════════════

runner.section("压力风暴 · 混合操作")

def test_stress_storm():
    grid = generate_maze(30, 30, 0.25, seed=12345)
    sm = SlimeMold(grid)

    strategies = ["shortest", "optimal"]
    rates = [0.0, 0.05, 0.15, 0.3, 0.5, 0.8]

    errors = 0
    total = 1000

    for i in range(total):
        start = (random.randint(0, 29), random.randint(0, 29))
        goal = (random.randint(0, 29), random.randint(0, 29))
        strategy = random.choice(strategies)
        rate = random.choice(rates)

        try:
            sm.find_path(start, goal, strategy=strategy, exploration_rate=rate)
        except Exception as e:
            errors += 1

    runner.assert_true(
        f"1000 次混合操作: {errors} 个错误",
        errors == 0,
        f"发生 {errors} 个异常"
    )

result, duration, memory = runner.measure(lambda: test_stress_storm())
runner.assert_performance(f"1000 次混合操作耗时", duration, 10000)


# ═══════════════════════════════════════════
# 测试 14: 最短路径 · 基准验证
# ═══════════════════════════════════════════

runner.section("最短路径 · 基准验证")

def test_shortest_path_benchmark():
    grid = [
        [0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 1, 0],
        [0, 1, 0, 0, 0, 1, 0],
        [0, 1, 0, 1, 0, 1, 0],
        [0, 1, 0, 0, 0, 1, 0],
        [0, 1, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (6, 6), strategy="shortest")

    expected_len = 13
    runner.assert_true(
        f"U 型迷宫 shortest 路径长度 = {expected_len}",
        len(path) == expected_len,
        f"实际长度 {len(path)}"
    )
    runner.assert_true(
        f"U 型迷宫路径合法",
        is_path_valid(grid, path)
    )

    path_opt = sm.find_path((0, 0), (6, 6), strategy="optimal", exploration_rate=0.15)
    runner.assert_true(
        f"U 型迷宫 optimal 路径长度 >= {expected_len}",
        len(path_opt) >= expected_len,
        f"实际长度 {len(path_opt)}"
    )

test_shortest_path_benchmark()


# ═══════════════════════════════════════════
# 测试 15: 起点终点相同 · 边界
# ═══════════════════════════════════════════

runner.section("起点终点相同 · 边界")

def test_same_start_goal():
    grid = generate_maze(20, 20, 0.25, seed=42)
    sm = SlimeMold(grid)

    for _ in range(50):
        r = random.randint(0, 19)
        c = random.randint(0, 19)
        if grid[r][c] == 0:
            path = sm.find_path((r, c), (r, c))
            runner.assert_true(
                f"({r},{c}) 自身到自身返回 [(r,c)]",
                path == [(r, c)]
            )

test_same_start_goal()


# ═══════════════════════════════════════════
# 测试 16: 终点不可达但起点自由
# ═══════════════════════════════════════════

runner.section("终点不可达 · 起点自由")

def test_goal_unreachable():
    grid = [
        [0, 0, 0, 0, 0],
        [0, 1, 1, 1, 0],
        [0, 1, 0, 1, 0],
        [0, 1, 1, 1, 0],
        [0, 0, 0, 0, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (2, 2), strategy="shortest")
    runner.assert_true("终点被包围时返回空列表", path == [])

test_goal_unreachable()


# ═══════════════════════════════════════════
# 测试 17: 性能基准 · 缓存命中
# ═══════════════════════════════════════════

runner.section("性能基准 · 缓存命中")

def test_cache_performance():
    """验证缓存命中后的性能提升"""
    grid = [[0] * 100 for _ in range(100)]
    sm = SlimeMold(grid)
    goal = (99, 99)

    # 第一次：计算气味场
    start1 = (0, 0)
    start2 = (0, 99)

    start_time = time.perf_counter()
    p1 = sm.find_path(start1, goal, strategy="shortest")
    t1 = (time.perf_counter() - start_time) * 1000

    start_time = time.perf_counter()
    p2 = sm.find_path(start2, goal, strategy="shortest")
    t2 = (time.perf_counter() - start_time) * 1000

    # 第二次应该明显更快（命中缓存）
    runner.assert_true(
        f"缓存命中后性能提升 (t1={t1:.2f}ms, t2={t2:.2f}ms)",
        t2 < t1 * 0.5,
        f"t1={t1:.2f}ms, t2={t2:.2f}ms"
    )
    runner.assert_true("两次路径终点正确", p1[-1] == goal and p2[-1] == goal)

test_cache_performance()


# ═══════════════════════════════════════════
# 最终汇总
# ═══════════════════════════════════════════

success = runner.summary()
sys.exit(0 if success else 1)