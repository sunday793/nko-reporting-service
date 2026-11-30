"""
Pure deviation calculation.

This module has no dependency on the database or HTTP layer.
It is tested directly without starting the API.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DeviationResult:
    deviation_pct: float | None
    warning: str | None


def calculate_deviation(value: float, target_value: float | None) -> DeviationResult:
    """
    Calculate the deviation of the actual value from the target value.

    Formula from the specification:
        deviation_pct = 100 * (value - target_value) / target_value

    Rules:
    - If target_value is missing or zero -> deviation_pct is None
      and a warning about a missing/incorrect target is returned.
    - If abs(deviation_pct) > 30 -> a warning is added.
    - Otherwise warning is None.

    Rounded to one decimal place, as in the specification example.
    """
    if target_value is None or target_value == 0:
        return DeviationResult(
            deviation_pct=None,
            warning="Целевое значение не задано или равно нулю",
        )

    deviation = 100.0 * (value - target_value) / target_value
    deviation_rounded = round(deviation, 1)

    if abs(deviation) > 30:
        if deviation > 0:
            warning = (
                f"Фактическое значение выше целевого более чем на 30% "
                f"({deviation_rounded}%)"
            )
        else:
            warning = (
                f"Фактическое значение ниже целевого более чем на 30% "
                f"({deviation_rounded}%)"
            )
    else:
        warning = None

    return DeviationResult(deviation_pct=deviation_rounded, warning=warning)
