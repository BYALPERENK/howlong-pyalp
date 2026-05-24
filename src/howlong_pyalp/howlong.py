"""
howlong: a minimal decorator for measuring function runtime.
"""

import time
from functools import wraps


def howlong(func=None, *, unit="ms", mode="perf"):
    """
    Measure and print the runtime of a function.

    Usage:
        @howlong
        def f(): ...

        @howlong()
        def f(): ...

        @howlong(unit="ms")
        def f(): ...

        @howlong(mode="cpu")
        def f(): ...

    Parameters
    ----------
    func : callable, optional
        The function to decorate. Filled in automatically when using
        ``@howlong`` without parentheses. Do not pass this explicitly.
    unit : {"auto", "s", "ms", "us", "ns"}, default "ms"
        Time unit for the printed output. ``"auto"`` picks the most
        readable one based on the actual elapsed time.
    mode : {"perf", "cpu"}, default "perf"
        Which clock to use.

        - ``"perf"`` : :func:`time.perf_counter`, wall-clock-like elapsed
          time including sleeps and I/O waits. Highest available resolution.
        - ``"cpu"``  : :func:`time.process_time`, CPU time only (sleep
          and I/O excluded).

    Returns
    -------
    callable
        The decorated function. Behaves identically to the original — same
        arguments, return value, and exceptions — but prints its runtime
        to standard output on every call.

    Raises
    ------
    ValueError
        If ``unit`` or ``mode`` is not one of the accepted values.

    Examples
    --------
    >>> @howlong
    ... def square(x):
    ...     return x * x
    >>> square(10)
    [square] 0.002 milliseconds
    100
    """
    units = {
        "s":  (1,    "seconds"),
        "ms": (1e3,  "milliseconds"),
        "us": (1e6,  "microseconds"),
        "ns": (1e9,  "nanoseconds"),
    }

    clocks = {
        "perf": time.perf_counter,
        "cpu":  time.process_time,
    }

    if mode not in clocks:
        raise ValueError(
            f"mode must be one of {list(clocks)}, got {mode!r}"
        )
    if unit != "auto" and unit not in units:
        raise ValueError(
            f"unit must be 'auto' or one of {list(units)}, got {unit!r}"
        )

    clock = clocks[mode]

    def format_time(seconds):
        if unit == "auto":
            if seconds >= 1:
                key = "s"
            elif seconds >= 1e-3:
                key = "ms"
            elif seconds >= 1e-6:
                key = "us"
            else:
                key = "ns"
        else:
            key = unit
        multiplier, name = units[key]
        precision = 0 if key == "ns" else 3
        return f"{seconds * multiplier:.{precision}f} {name}"

    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            start = clock()
            try:
                return f(*args, **kwargs)
            finally:
                elapsed = clock() - start
                print(f"[{f.__name__}] {format_time(elapsed)}")
        return wrapper

    # Bare form: @howlong  -> func is the decorated function
    if func is not None and callable(func):
        return decorator(func)

    # Parenthesized form: @howlong() or @howlong(unit=..., mode=...)
    return decorator
