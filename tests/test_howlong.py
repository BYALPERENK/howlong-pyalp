"""Tests for the howlong decorator."""

import re
import time

import pytest

from howlong_pyalp import howlong


# ---------------------------------------------------------------------------
# Core behavior
# ---------------------------------------------------------------------------

def test_return_value_is_preserved(capsys):
    """The decorator must not alter the wrapped function's return value."""
    @howlong
    def add(a, b):
        return a + b

    assert add(2, 3) == 5


def test_metadata_is_preserved():
    """functools.wraps should keep name, docstring, and annotations intact."""
    @howlong
    def documented(x: int) -> int:
        """Return the square of x."""
        return x * x

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Return the square of x."
    assert documented.__annotations__ == {"x": int, "return": int}
    # The original function should be reachable for introspection.
    assert hasattr(documented, "__wrapped__")


def test_exception_propagates_and_timing_still_printed(capsys):
    """If the function raises, the exception bubbles up but timing is printed."""
    @howlong
    def fails():
        raise ValueError("oops")

    with pytest.raises(ValueError, match="oops"):
        fails()

    output = capsys.readouterr().out
    assert "[fails]" in output


# ---------------------------------------------------------------------------
# Three calling forms
# ---------------------------------------------------------------------------

def test_bare_form(capsys):
    """@howlong without parentheses should work."""
    @howlong
    def f():
        return 1

    assert f() == 1
    assert "[f]" in capsys.readouterr().out


def test_parenthesized_form(capsys):
    """@howlong() with empty parentheses should work."""
    @howlong()
    def f():
        return 1

    assert f() == 1
    assert "[f]" in capsys.readouterr().out


def test_configured_form(capsys):
    """@howlong(unit=...) with keyword arguments should work."""
    @howlong(unit="us")
    def f():
        return 1

    assert f() == 1
    assert "microseconds" in capsys.readouterr().out


# ---------------------------------------------------------------------------
# Unit parameter
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "unit, expected_word",
    [
        ("s", "seconds"),
        ("ms", "milliseconds"),
        ("us", "microseconds"),
        ("ns", "nanoseconds"),
    ],
)
def test_unit_parameter_uses_correct_word(capsys, unit, expected_word):
    """Each unit should result in the full word in the output."""
    @howlong(unit=unit)
    def f():
        return None

    f()
    assert expected_word in capsys.readouterr().out


def test_auto_unit_produces_known_word(capsys):
    """The 'auto' unit should still produce one of the four known unit words."""
    @howlong(unit="auto")
    def f():
        return sum(range(10_000))

    f()
    output = capsys.readouterr().out
    assert any(
        word in output
        for word in ("seconds", "milliseconds", "microseconds", "nanoseconds")
    )


# ---------------------------------------------------------------------------
# Mode parameter
# ---------------------------------------------------------------------------

def _parse_ms_value(output, func_name):
    """Pull the numeric value (in ms) out of '[name] X.XXX milliseconds'."""
    match = re.search(rf"\[{func_name}\] ([\d.]+) milliseconds", output)
    assert match is not None, f"Could not parse output: {output!r}"
    return float(match.group(1))


def test_cpu_mode_excludes_sleep_time(capsys):
    """time.sleep should NOT contribute to CPU-mode measurement."""
    sleep_seconds = 0.2

    @howlong(mode="perf", unit="ms")
    def perf_sleep():
        time.sleep(sleep_seconds)

    @howlong(mode="cpu", unit="ms")
    def cpu_sleep():
        time.sleep(sleep_seconds)

    perf_sleep()
    cpu_sleep()
    output = capsys.readouterr().out

    perf_ms = _parse_ms_value(output, "perf_sleep")
    cpu_ms = _parse_ms_value(output, "cpu_sleep")

    # perf should be close to 200 ms (with some tolerance for scheduler jitter)
    assert perf_ms >= sleep_seconds * 1000 * 0.8
    # cpu should be a tiny fraction of the sleep duration
    assert cpu_ms < sleep_seconds * 1000 * 0.2


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

def test_invalid_unit_raises_value_error():
    """An unknown unit string must raise ValueError."""
    with pytest.raises(ValueError, match="unit"):
        @howlong(unit="xyz")
        def f():
            pass


def test_invalid_mode_raises_value_error():
    """An unknown mode string must raise ValueError."""
    with pytest.raises(ValueError, match="mode"):
        @howlong(mode="abc")
        def f():
            pass
