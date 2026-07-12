class SlimeMoldError(Exception):
    """所有 SlimeMold 异常的基类。"""
    pass


class InvalidParameterError(SlimeMoldError):
    """入参类型/值不合法。"""
    pass


class OutOfBoundsError(SlimeMoldError):
    """坐标越界。"""
    pass


class BlockedCellError(SlimeMoldError):
    """坐标落在障碍物上。"""
    pass