import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 在导入 slime_mold 之前，强行设置语言
import locale
try:
    locale.setlocale(locale.LC_ALL, "en_US.UTF-8")
except locale.Error:
    locale.setlocale(locale.LC_ALL, "English_United States")

# localizer 是单例实例，直接清空并重载
from slime_mold.exceptions.localizer import localizer
localizer._texts = {}
localizer._load()

from slime_mold import SlimeMold

def try_it(label, fn):
    print(f"\n{'─'*50}")
    print(f"【{label}】")
    print(f"{'─'*50}")
    try:
        result = fn()
        print(f"→ Result: {result}")
    except Exception as e:
        print(f"→ Caught: {e}")

grid = [
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0],
    [0, 0, 0, 0, 0],
]
sm = SlimeMold(grid)

try_it("start = None", lambda: sm.find_path(None, (4, 4)))
try_it("goal = 'bottom-right'", lambda: sm.find_path((0, 0), "bottom-right"))
try_it("start out of bounds", lambda: sm.find_path((99, 99), (0, 0)))
try_it("start on wall", lambda: sm.find_path((1, 1), (4, 4)))
try_it("goal on wall", lambda: sm.find_path((0, 0), (1, 1)))
try_it("strategy = 'warp'", lambda: sm.find_path((0, 0), (4, 4), strategy="warp"))
try_it("start wrong length", lambda: sm.find_path((0,), (4, 4)))
try_it("coordinates are float", lambda: sm.find_path((0, 0), (2.5, 3.0)))

print(f"\n{'='*50}")
print("English error messages triggered ✓")
print(f"{'='*50}")