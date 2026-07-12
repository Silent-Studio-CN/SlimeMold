import sys
sys.path.insert(0, ".")

from slime_mold import SlimeMold
from slime_mold.exceptions import InvalidParameterError


def test_straight_path():
    grid = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (0, 2))
    assert path == [(0, 0), (0, 1), (0, 2)], f"直线路径失败: {path}"
    print("✓ test_straight_path 通过")


def test_obstacle_detour():
    grid = [
        [0, 0, 0, 0],
        [0, 1, 1, 0],
        [0, 0, 0, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (0, 3))
    assert path == [(0, 0), (0, 1), (0, 2), (0, 3)] or path == [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (2, 3), (1, 3), (0, 3)], f"绕障碍物路径异常: {path}"
    print("✓ test_obstacle_detour 通过")


def test_no_path():
    grid = [
        [0, 1, 0],
        [1, 1, 1],
        [0, 1, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (2, 2))
    assert path == [], f"不可达路径应返回空列表: {path}"
    print("✓ test_no_path 通过")


def test_dead_end():
    grid = [
        [0, 0, 1],
        [1, 0, 1],
        [1, 0, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (2, 2))
    assert path == [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)], f"死路测试失败: {path}"
    print("✓ test_dead_end 通过")


def test_optimal_strategy():
    grid = [
        [0, 0, 0],
        [0, 0, 0],
        [0, 0, 0],
    ]
    sm = SlimeMold(grid)
    path = sm.find_path((0, 0), (2, 2), strategy="optimal")
    assert len(path) == 5, f"optimal 策略路径长度应为5: {path}"
    assert path[0] == (0, 0)
    assert path[-1] == (2, 2)
    print("✓ test_optimal_strategy 通过")


def test_bad_strategy():
    grid = [[0, 0], [0, 0]]
    sm = SlimeMold(grid)
    try:
        sm.find_path((0, 0), (1, 1), strategy="fast")
        assert False, "应抛出 InvalidParameterError"
    except InvalidParameterError as e:
        assert "shortest" in str(e) or "optimal" in str(e)
    print("✓ test_bad_strategy 通过")


if __name__ == "__main__":
    test_straight_path()
    test_obstacle_detour()
    test_no_path()
    test_dead_end()
    test_optimal_strategy()
    test_bad_strategy()
    print("\n全部 6 个核心测试通过。")