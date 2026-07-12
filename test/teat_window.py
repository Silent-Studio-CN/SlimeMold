import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from slime_mold import SlimeMold

# ═══════════════════════════════════════════
# 窗口1：默认样式 shortest
# ═══════════════════════════════════════════
print("窗口1：默认样式 + shortest 策略")
grid1 = [
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0, 1, 1, 1, 1, 0],
    [0, 0, 0, 1, 0, 0, 0, 0, 1, 0],
    [0, 1, 0, 1, 1, 1, 1, 0, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 1, 0],
    [0, 1, 1, 1, 0, 1, 1, 1, 1, 0],
    [0, 0, 0, 1, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 1, 1, 1, 1, 1, 1, 0],
    [0, 1, 0, 0, 0, 0, 0, 0, 1, 0],
    [0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
]
sm1 = SlimeMold(grid1)
sm1.window(start=(0, 0), goal=(9, 9), strategy="shortest", cell_size=50, delay=0.02)

# ═══════════════════════════════════════════
# 窗口2：optimal + 高探索率
# ═══════════════════════════════════════════
print("\n窗口2：optimal + exploration_rate=0.5")
grid2 = [
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0],
]
sm2 = SlimeMold(grid2)
sm2.window(start=(0, 0), goal=(4, 4), strategy="optimal", exploration_rate=0.5,
           cell_size=80, delay=0.05, title="高探索率 optimal")

# ═══════════════════════════════════════════
# 窗口3：自定义样式
# ═══════════════════════════════════════════
print("\n窗口3：自定义样式——暗色主题")
grid3 = [
    [0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 0, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 1, 0],
    [0, 0, 0, 0, 0, 0, 0],
]
sm3 = SlimeMold(grid3)
sm3.window(
    start=(0, 0), goal=(4, 6), strategy="optimal",
    cell_size=60, delay=0.03, title="暗色主题",
    style={
        "floor": "#1e1e2e",
        "wall": "#45475a",
        "wall_border": "#313244",
        "path": "#f5c2e7",
        "path_border": "#cba6f7",
        "start": "#a6e3a1",
        "goal": "#fab387",
        "start_label": "起",
        "goal_label": "终",
        "background": "#11111b",
    }
)

# ═══════════════════════════════════════════
# 窗口4：控制台输出关闭
# ═══════════════════════════════════════════
print("\n窗口4：verbose=False（控制台静默）")
grid4 = [
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0],
]
sm4 = SlimeMold(grid4)
sm4.window(start=(0, 0), goal=(4, 4), strategy="shortest",
           cell_size=70, delay=0.03, verbose=False, title="静默模式")

# ═══════════════════════════════════════════
# 窗口5：JSON 格式控制台输出
# ═══════════════════════════════════════════
print("\n窗口5：console_format='json'")
sm5 = SlimeMold(grid4)
sm5.window(start=(0, 0), goal=(4, 4), strategy="optimal",
           cell_size=70, delay=0.02, console_format="json", title="JSON 输出")

# ═══════════════════════════════════════════
# 窗口6：plain 格式控制台输出
# ═══════════════════════════════════════════
print("\n窗口6：console_format='plain'")
sm6 = SlimeMold(grid4)
sm6.window(start=(0, 0), goal=(4, 4), strategy="shortest",
           cell_size=70, delay=0.02, console_format="plain", title="Plain 输出")

# ═══════════════════════════════════════════
# 窗口7：大迷宫 30×30
# ═══════════════════════════════════════════
print("\n窗口7：30×30 随机迷宫")
import random
random.seed(42)
size = 30
grid7 = [[0]*size for _ in range(size)]
for r in range(size):
    for c in range(size):
        if (r, c) in ((0, 0), (size-1, size-1)):
            continue
        if random.random() < 0.25:
            grid7[r][c] = 1
sm7 = SlimeMold(grid7)
sm7.window(start=(0, 0), goal=(size-1, size-1), strategy="optimal",
           cell_size=20, delay=0.01, title="30×30 随机迷宫")

# ═══════════════════════════════════════════
# 窗口8：无路径
# ═══════════════════════════════════════════
print("\n窗口8：无路径地图")
grid8 = [
    [0, 1, 0],
    [1, 1, 1],
    [0, 1, 0],
]
sm8 = SlimeMold(grid8)
sm8.window(start=(0, 0), goal=(2, 2), cell_size=100, title="无路径")

# ═══════════════════════════════════════════
# 窗口9：起终点相同
# ═══════════════════════════════════════════
print("\n窗口9：起点=终点")
sm9 = SlimeMold([[0]*5 for _ in range(5)])
sm9.window(start=(2, 2), goal=(2, 2), cell_size=80, title="起点=终点")

# ═══════════════════════════════════════════
# 窗口10：1×10 极窄
# ═══════════════════════════════════════════
print("\n窗口10：1×10 极窄通道")
grid10 = [[0, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
sm10 = SlimeMold(grid10)
sm10.window(start=(0, 0), goal=(0, 9), strategy="shortest",
            cell_size=60, delay=0.1, title="1×10 直线")

print("\n全部 10 个窗口测试完成。")