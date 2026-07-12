import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from slime_mold import SlimeMold
import time

# ═══════════════════════════════════════════
# 场景1：游戏地图 — 星海争霸式迷宫
# ═══════════════════════════════════════════
print("=" * 60)
print("场景1：RTS 游戏寻路 — 基地到矿区")
print("=" * 60)

rts_map = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0],
    [0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0],
    [1, 1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
]

sm_rts = SlimeMold(rts_map)

# 基地(6,0)到矿区(6,14) — shortest
t0 = time.perf_counter()
path_rts = sm_rts.find_path((6, 0), (6, 14), strategy="shortest")
t1 = time.perf_counter()
print(f"shortest: {len(path_rts)} 步, {t1-t0:.4f}ms")
print(f"路径: {path_rts}")

# 多兵种走不同路线 — optimal 跑 5 次
print("\n5 个兵种分别寻路 (optimal):")
for i in range(5):
    p = sm_rts.find_path((6, 0), (6, 14), strategy="optimal")
    print(f"  兵种{i+1}: {len(p)} 步, 路径={p}")

print()

# ═══════════════════════════════════════════
# 场景2：物流仓储 — 仓库通道拣货
# ═══════════════════════════════════════════
print("=" * 60)
print("场景2：仓库拣货 — 货架间通道")
print("=" * 60)

# 0=通道, 1=货架
warehouse = [
    [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
    [0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0],
    [0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
]

sm_wh = SlimeMold(warehouse)

# 入口(4,0) → 取货(0,2) → 打包(0,8) → 出口(4,10)
leg1 = sm_wh.find_path((4, 0), (0, 2))
leg2 = sm_wh.find_path((0, 2), (0, 8))
leg3 = sm_wh.find_path((0, 8), (4, 10))

print(f"入口→取货: {len(leg1)} 步")
print(f"取货→打包: {len(leg2)} 步")
print(f"打包→出口: {len(leg3)} 步")
print(f"总步数: {len(leg1) + len(leg2) + len(leg3) - 2}")

# 拣货员走 optimal（会绕路看别的货架）
print("\n拣货员走 optimal（可能绕路看其他货架）:")
p_wh = sm_wh.find_path((4, 0), (0, 2), strategy="optimal", exploration_rate=0.2)
print(f"  {len(p_wh)} 步, 路径={p_wh}")
print()

# ═══════════════════════════════════════════
# 场景3：机器人真空吸尘器 — 房间全覆盖对比
# ═══════════════════════════════════════════
print("=" * 60)
print("场景3：扫地机器人 — 客厅到充电座")
print("=" * 60)

# 0=空地, 1=家具/墙
living_room = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 1, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 1, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
    [0, 1, 1, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 1, 0, 0, 0, 0],
]

sm_room = SlimeMold(living_room)

# 当前位置(7,0) → 充电座(0,9)
t0 = time.perf_counter()
path_room_s = sm_room.find_path((7, 0), (0, 9), strategy="shortest")
t1 = time.perf_counter()
path_room_o = sm_room.find_path((7, 0), (0, 9), strategy="optimal", exploration_rate=0.2)

print(f"shortest: {len(path_room_s)} 步, {t1-t0:.4f}ms")
print(f"optimal:  {len(path_room_o)} 步")
print(f"差异:     {len(path_room_o) - len(path_room_s)} 步")

# 如果沙发下卡了东西，shortest 会撞墙
# 模拟：把 shortest 路径第5步变成障碍物
if len(path_room_s) > 5:
    r5, c5 = path_room_s[5]
    living_room[r5][c5] = 1  # 临时障碍
    sm_room_blocked = SlimeMold(living_room)
    p_blocked = sm_room_blocked.find_path((7, 0), (0, 9), strategy="shortest")
    p_adapt = sm_room_blocked.find_path((7, 0), (0, 9), strategy="optimal", exploration_rate=0.2)
    print(f"\n中途障碍物出现后:")
    print(f"  shortest 重算: {len(p_blocked) if p_blocked else '无路径'} 步")
    print(f"  optimal 重算:  {len(p_adapt) if p_adapt else '无路径'} 步")
print()

# ═══════════════════════════════════════════
# 场景4：城市路网 — 地铁/自行车混合
# ═══════════════════════════════════════════
print("=" * 60)
print("场景4：城市交通 — 家到公司")
print("=" * 60)

# 0=可通行, 1=封闭施工
city = [
    [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
]

sm_city = SlimeMold(city)

# 家(6,0) → 公司(0,11) → 餐厅(6,6) → 家(6,0)
commute1 = sm_city.find_path((6, 0), (0, 11))
commute2 = sm_city.find_path((0, 11), (6, 6))
commute3 = sm_city.find_path((6, 6), (6, 0))

print(f"家→公司:    {len(commute1)} 步")
print(f"公司→餐厅:  {len(commute2)} 步")
print(f"餐厅→家:    {len(commute3)} 步")
print(f"全天通勤:    {len(commute1) + len(commute2) + len(commute3) - 2} 步")

# 晚高峰某路段封闭
city[3][2] = 1
sm_city_night = SlimeMold(city)
commute1_night = sm_city_night.find_path((6, 0), (0, 11))
print(f"\n晚高峰封路后 家→公司: {len(commute1_night)} 步 (原{len(commute1)}步)")

# 同一时间多个骑手送餐（从家出发到各处）
print("\n5 个骑手同时出发 (optimal, 自然分散):")
destinations = [(0, 2), (0, 8), (3, 7), (6, 11), (4, 10)]
for i, dest in enumerate(destinations):
    p = sm_city.find_path((6, 0), dest, strategy="optimal", exploration_rate=0.15)
    print(f"  骑手{i+1} → {dest}: {len(p)} 步")

print()

# ═══════════════════════════════════════════
# 场景5：大规模验证 — 100×100 随机城市
# ═══════════════════════════════════════════
print("=" * 60)
print("场景5：100×100 随机城市路网 性能测试")
print("=" * 60)

import random
random.seed(123)
size = 100
big_city = [[0]*size for _ in range(size)]
for r in range(size):
    for c in range(size):
        if (r, c) in ((0, 0), (size-1, size-1)):
            continue
        if random.random() < 0.25:
            big_city[r][c] = 1

# 确保 (0,0) 和 (size-1, size-1) 可通行
big_city[0][0] = 0
big_city[size-1][size-1] = 0

# 找一个确保可通行的第三点作为换终点测试
alt_goal = (size-1, size-1)
for r in range(size-1, max(size-6, 0), -1):
    for c in range(min(10, size)):
        if big_city[r][c] == 0 and (r, c) != (size-1, size-1):
            alt_goal = (r, c)
            break
    if alt_goal != (size-1, size-1):
        break

# 找一个确保可通行的 alt_start
alt_start = (0, 0)
for r in range(min(5, size)):
    for c in range(min(10, size)):
        if big_city[r][c] == 0 and (r, c) != (0, 0):
            alt_start = (r, c)
            break
    if alt_start != (0, 0):
        break

sm_big_city = SlimeMold(big_city)

# 初次 BFS
t0 = time.perf_counter()
p_big = sm_big_city.find_path((0, 0), (size-1, size-1), strategy="shortest")
t1 = time.perf_counter()
print(f"初次 BFS + 寻路: {t1-t0:.4f}ms, 路径长度={len(p_big)} 步")

# 缓存命中：换起点
t0 = time.perf_counter()
p_big2 = sm_big_city.find_path(alt_start, (size-1, size-1), strategy="shortest")
t1 = time.perf_counter()
print(f"缓存命中寻路:     {t1-t0:.4f}ms, 路径长度={len(p_big2)} 步")

# 换终点刷新缓存
t0 = time.perf_counter()
p_big3 = sm_big_city.find_path((0, 0), alt_goal, strategy="shortest")
t1 = time.perf_counter()
print(f"换终点重算:       {t1-t0:.4f}ms, 路径长度={len(p_big3)} 步")

# 100 次 optimal
t0 = time.perf_counter()
for _ in range(100):
    sm_big_city.find_path((0, 0), (size-1, size-1), strategy="optimal", exploration_rate=0.15)
t1 = time.perf_counter()
print(f"100 次 optimal:   {t1-t0:.4f}ms (均{(t1-t0)/100:.4f}ms/次)")

print()

# ═══════════════════════════════════════════
print("=" * 60)
print("5 个真实场景全部完成")
print("=" * 60)