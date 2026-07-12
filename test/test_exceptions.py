import sys
sys.path.insert(0, ".")

from slime_mold import SlimeMold
from slime_mold.exceptions import InvalidParameterError, OutOfBoundsError, BlockedCellError


grid = [
    [0, 0, 0],
    [0, 1, 0],
    [0, 0, 0],
]
sm = SlimeMold(grid)


def test_start_not_tuple():
    try:
        sm.find_path("abc", (2, 2))
        assert False
    except InvalidParameterError:
        pass
    print("✓ test_start_not_tuple 通过")


def test_goal_not_tuple():
    try:
        sm.find_path((0, 0), 123)
        assert False
    except InvalidParameterError:
        pass
    print("✓ test_goal_not_tuple 通过")


def test_start_wrong_length():
    try:
        sm.find_path((0,), (2, 2))
        assert False
    except InvalidParameterError:
        pass
    print("✓ test_start_wrong_length 通过")


def test_start_out_of_bounds():
    try:
        sm.find_path((99, 99), (1, 1))
        assert False
    except OutOfBoundsError:
        pass
    print("✓ test_start_out_of_bounds 通过")


def test_goal_out_of_bounds():
    try:
        sm.find_path((0, 0), (-1, 0))
        assert False
    except OutOfBoundsError:
        pass
    print("✓ test_goal_out_of_bounds 通过")


def test_start_blocked():
    try:
        sm.find_path((1, 1), (2, 2))
        assert False
    except BlockedCellError:
        pass
    print("✓ test_start_blocked 通过")


def test_goal_blocked():
    try:
        sm.find_path((0, 0), (1, 1))
        assert False
    except BlockedCellError:
        pass
    print("✓ test_goal_blocked 通过")


def test_bad_strategy():
    try:
        sm.find_path((0, 0), (2, 2), strategy="fast")
        assert False
    except InvalidParameterError:
        pass
    print("✓ test_bad_strategy 通过")


if __name__ == "__main__":
    test_start_not_tuple()
    test_goal_not_tuple()
    test_start_wrong_length()
    test_start_out_of_bounds()
    test_goal_out_of_bounds()
    test_start_blocked()
    test_goal_blocked()
    test_bad_strategy()
    print("\n全部 8 个异常测试通过。")