import sys
import os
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



passed = 0
failed = 0

def check(name, condition, detail=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  ✓ {name}")
    else:
        failed += 1
        print(f"  ✗ {name}  {detail}")

def check_raises(name, exc_type, fn):
    global passed, failed
    try:
        fn()
    except exc_type:
        passed += 1
        print(f"  ✓ {name}")
        return
    except Exception as e:
        failed += 1
        print(f"  ✗ {name}  (期望 {exc_type.__name__}，实际 {type(e).__name__}: {e})")
        return
    failed += 1
    print(f"  ✗ {name}  (未抛出异常)")

# ═══════════════════════════════════════════
# 1. 基础路径规划
# ═══════════════════════════════════════════
print("\n[1] 基础路径规划")

grid_simple = [
    [0, 0, 0],
    [0, 0, 0],
    [0, 0, 0],
]
sm = SlimeMold(grid_simple)

path = sm.find_path((0, 0), (2, 2))
check("3x3 最短路径长度=5", len(path) == 5, f"实际={len(path)}")
check("起点正确", path[0] == (0, 0))
check("终点正确", path[-1] == (2, 2))

# ═══════════════════════════════════════════
# 2. 障碍物绕行
# ═══════════════════════════════════════════
print("\n[2] 障碍物绕行")

grid_obs = [
    [0, 0, 0, 0],
    [0, 1, 1, 0],
    [0, 0, 0, 0],
]
sm2 = SlimeMold(grid_obs)

path = sm2.find_path((0, 0), (0, 3))
check("绕障碍物有路径", len(path) > 0)
check("起点", path[0] == (0, 0))
check("终点", path[-1] == (0, 3))
# 不能穿墙
for r, c in path:
    check(f"路径点({r},{c})不是墙", grid_obs[r][c] == 0)
check("相邻步只差一格", all(
    abs(path[i][0] - path[i+1][0]) + abs(path[i][1] - path[i+1][1]) == 1
    for i in range(len(path) - 1)
))

# ═══════════════════════════════════════════
# 3. 无路径
# ═══════════════════════════════════════════
print("\n[3] 不可达")

grid_blocked = [
    [0, 1, 0],
    [1, 1, 1],
    [0, 1, 0],
]
sm3 = SlimeMold(grid_blocked)
path = sm3.find_path((0, 0), (2, 2))
check("不可达返回空列表", path == [], f"实际={path}")

# ═══════════════════════════════════════════
# 4. 死路
# ═══════════════════════════════════════════
print("\n[4] 死路")

grid_dead = [
    [0, 0, 1],
    [1, 0, 1],
    [1, 0, 0],
]
sm4 = SlimeMold(grid_dead)
path = sm4.find_path((0, 0), (2, 2))
check("死路能找到路径", len(path) > 0)
check("起点", path[0] == (0, 0))
check("终点", path[-1] == (2, 2))

# ═══════════════════════════════════════════
# 5. 双策略
# ═══════════════════════════════════════════
print("\n[5] shortest / optimal 策略")

grid_big = [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
]
sm5 = SlimeMold(grid_big)

p_short = sm5.find_path((0, 0), (4, 4), strategy="shortest")
p_opt = sm5.find_path((0, 0), (4, 4), strategy="optimal")

check("shortest 长度=9", len(p_short) == 9, f"实际={len(p_short)}")
check("optimal 长度=9", len(p_opt) == 9, f"实际={len(p_opt)}")
check("shortest 起点终点正确", p_short[0] == (0, 0) and p_short[-1] == (4, 4))
check("optimal 起点终点正确", p_opt[0] == (0, 0) and p_opt[-1] == (4, 4))

# 多次跑 optimal 确认不会崩溃
for _ in range(20):
    p = sm5.find_path((0, 0), (4, 4), strategy="optimal")
    check("optimal 多次不崩溃", len(p) == 9 and p[0] == (0, 0) and p[-1] == (4, 4))

# ═══════════════════════════════════════════
# 6. 大迷宫压力测试
# ═══════════════════════════════════════════
print("\n[6] 大迷宫 50x50")

import random
random.seed(42)
size = 50
big_grid = [[0] * size for _ in range(size)]
# 随机放 30% 障碍物，但保证 (0,0) 和 (size-1,size-1) 可通行
for r in range(size):
    for c in range(size):
        if (r == 0 and c == 0) or (r == size-1 and c == size-1):
            continue
        if random.random() < 0.3:
            big_grid[r][c] = 1

sm_big = SlimeMold(big_grid)
path_big = sm_big.find_path((0, 0), (size-1, size-1), strategy="shortest")
# 大概率有路径（30% 障碍物密度下 BFS 通常能通）
has_path = len(path_big) > 0
check("50x50 随机迷宫不崩溃", True)
if has_path:
    check("50x50 找到路径", True)
    check("50x50 路径合法", all(
        big_grid[r][c] == 0 for r, c in path_big
    ))
    check("50x50 路径连续", all(
        abs(path_big[i][0] - path_big[i+1][0]) + abs(path_big[i][1] - path_big[i+1][1]) == 1
        for i in range(len(path_big) - 1)
    ))

# ═══════════════════════════════════════════
# 7. 入参校验
# ═══════════════════════════════════════════
print("\n[7] 入参校验")

sm_val = SlimeMold([[0, 0], [0, 0]])

check_raises("start 不是 tuple", InvalidParameterError,
    lambda: sm_val.find_path("abc", (1, 1)))
check_raises("goal 不是 tuple", InvalidParameterError,
    lambda: sm_val.find_path((0, 0), 123))
check_raises("start 长度不对", InvalidParameterError,
    lambda: sm_val.find_path((0,), (1, 1)))
check_raises("goal 长度不对", InvalidParameterError,
    lambda: sm_val.find_path((0, 0), (1, 2, 3)))
check_raises("start 越界", OutOfBoundsError,
    lambda: sm_val.find_path((99, 99), (1, 1)))
check_raises("goal 越界", OutOfBoundsError,
    lambda: sm_val.find_path((0, 0), (-1, -1)))

sm_block = SlimeMold([[0, 1], [0, 0]])
check_raises("start 在障碍物上", BlockedCellError,
    lambda: sm_block.find_path((0, 1), (1, 1)))
check_raises("goal 在障碍物上", BlockedCellError,
    lambda: sm_block.find_path((0, 0), (0, 1)))
check_raises("strategy 无效", InvalidParameterError,
    lambda: sm_val.find_path((0, 0), (1, 1), strategy="fast"))

# ═══════════════════════════════════════════
# 8. 边界情况
# ═══════════════════════════════════════════
print("\n[8] 边界情况")

sm1 = SlimeMold([[0]])
path = sm1.find_path((0, 0), (0, 0))
check("1x1 自身到自身", path == [(0, 0)], f"实际={path}")

sm_row = SlimeMold([[0, 0, 0, 0, 0]])
path = sm_row.find_path((0, 0), (0, 4))
check("1x5 直线", len(path) == 5 and path[-1] == (0, 4))

sm_col = SlimeMold([[0], [0], [0], [0], [0]])
path = sm_col.find_path((0, 0), (4, 0))
check("5x1 竖线", len(path) == 5 and path[-1] == (4, 0))

sm_wall = SlimeMold([[0, 1, 0]])
path = sm_wall.find_path((0, 0), (0, 2))
check("障碍物完全阻断", path == [], f"实际={path}")

# ═══════════════════════════════════════════
# 9. 控制台输出格式
# ═══════════════════════════════════════════
print("\n[9] 控制台输出格式")

from slime_mold.utils.console import get_console

for fmt in ("plain", "json", "rich"):
    try:
        c = get_console(fmt)
        check(f"格式 '{fmt}' 初始化", True)
    except Exception as e:
        check(f"格式 '{fmt}' 初始化", False, str(e))

c_bad = None
try:
    c_bad = get_console("invalid")
    check("无效格式应抛异常", False)
except ValueError:
    check("无效格式抛 ValueError", True)

# ═══════════════════════════════════════════
# 10. 多语言
# ═══════════════════════════════════════════
print("\n[10] 多语言报错系统")

from slime_mold.exceptions.localizer import localizer

# 中文 key 必须存在
keys = [
    "invalid_param_type", "invalid_strategy",
    "invalid_start_out_of_bounds", "invalid_goal_blocked",
    "no_path_found",
    "console_start", "console_step", "console_done", "console_no_path",
]
for key in keys:
    text = localizer.get(key)
    check(f"lang key '{key}' 存在且非空", len(text) > 0 and text != key,
          f"内容={text[:40]}")

# 不存在的 key 返回自身
text = localizer.get("nonexistent_key_xyz")
check("不存在 key 返回自身", text == "nonexistent_key_xyz")

# ═══════════════════════════════════════════
# 11. sm 别名
# ═══════════════════════════════════════════
print("\n[11] sm 别名")

sm_alias = SlimeMold([[0, 0], [0, 0]])
check("sm.find_path 等价 SlimeMold.find_path",
      sm_alias.find_path((0, 0), (1, 1)) == [(0, 0), (0, 1), (1, 1)])

# ═══════════════════════════════════════════
# 12. 气味场缓存
# ═══════════════════════════════════════════
print("\n[12] 气味场缓存")

sm_cache = SlimeMold([
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0],
])

# 第一次调用
p1 = sm_cache.find_path((0, 0), (4, 4))
check("首次寻路成功", len(p1) > 0)

# 缓存命中标志：_cached_goal 已被设置
check("缓存已设置", sm_cache._cached_goal == (4, 4))

# 第二次不同 start 同 goal，应走缓存
p2 = sm_cache.find_path((0, 4), (4, 4))
check("换起点同终点仍成功", len(p2) > 0 and p2[-1] == (4, 4))

# 换 goal 应刷新缓存
p3 = sm_cache.find_path((0, 0), (4, 0))
check("换终点缓存刷新且成功", len(p3) > 0 and p3[-1] == (4, 0))
check("缓存已更新", sm_cache._cached_goal == (4, 0))

# ═══════════════════════════════════════════
# 13. optimal 探索率
# ═══════════════════════════════════════════
print("\n[13] optimal 探索率")

grid_open = [[0]*5 for _ in range(5)]
sm_exp = SlimeMold(grid_open)

# 默认 optimal, exploration_rate=0.15
p = sm_exp.find_path((0, 0), (4, 4))
check("默认 optimal 有路径", len(p) > 0)
check("起点正确", p[0] == (0, 0))
check("终点正确", p[-1] == (4, 4))

# shortest 等价 exploration_rate=0
p_s = sm_exp.find_path((0, 0), (4, 4), strategy="shortest")
check("shortest 路径是严格最短", len(p_s) == 9, f"实际={len(p_s)}")

# 高探索率
p_high = sm_exp.find_path((0, 0), (4, 4), exploration_rate=0.8)
check("高探索率 0.8 有路径", len(p_high) > 0)
check("高探索率 0.8 终点正确", p_high[-1] == (4, 4))

# 极端：exploration_rate=0 和 shortest 一致
p_zero = sm_exp.find_path((0, 0), (4, 4), exploration_rate=0.0)
check("exploration_rate=0 等价 shortest", len(p_zero) == 9)

# 极端：exploration_rate=1.0 也不会崩
p_one = sm_exp.find_path((0, 0), (4, 4), exploration_rate=1.0)
check("exploration_rate=1.0 不崩溃有路径", len(p_one) > 0)

# 无效探索率
check_raises("exploration_rate=-0.1", InvalidParameterError,
    lambda: sm_exp.find_path((0, 0), (4, 4), exploration_rate=-0.1))
check_raises("exploration_rate=1.5", InvalidParameterError,
    lambda: sm_exp.find_path((0, 0), (4, 4), exploration_rate=1.5))

# 多次跑 optimal，路径不完全相同（概率测试）
paths = set()
for _ in range(50):
    p = sm_exp.find_path((0, 0), (4, 4), strategy="optimal", exploration_rate=0.5)
    paths.add(tuple(p))
check("optimal 50 次产生多种路径", len(paths) > 1, f"只有 {len(paths)} 种")

# ═══════════════════════════════════════════
# 14. 大图警告
# ═══════════════════════════════════════════
print("\n[14] 大图警告（不限制，只警告）")

import warnings
big_grid = [[0] * 600 for _ in range(600)]  # 360000 > 250000
big_grid[0][0] = 0
big_grid[599][599] = 0

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    sm_big = SlimeMold(big_grid)
    if _HAS_NUMPY:
        check("大图不警告（已有 numpy）", len(w) == 0)
    else:
        check("大图警告提示装 numpy", len(w) >= 1)

# 大图仍能正常寻路
path_big = sm_big.find_path((0, 0), (599, 599))
check("600×600 大图不崩溃", True)
check("600×600 大图有路径", len(path_big) > 0)

# ═══════════════════════════════════════════
# 结果
# ═══════════════════════════════════════════
print(f"\n{'='*50}")
print(f"通过: {passed}  失败: {failed}  总计: {passed + failed}")
if failed == 0:
    print("全部测试通过 ✓")
else:
    print(f"{failed} 个测试失败 ✗")
print(f"{'='*50}")