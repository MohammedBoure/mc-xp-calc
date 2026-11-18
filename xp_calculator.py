"""وحدة حساب نقاط الخبرة (XP) المطلوبة للوصول إلى مستوى معين."""

from dataclasses import dataclass
from typing import Literal

ScalingMode = Literal["fixed", "linear", "exponential"]


@dataclass(frozen=True)
class LevelRequirement:
    """يمثل متطلبات النقاط للانتقال من مستوى إلى المستوى التالي."""

    from_level: int
    to_level: int
    xp_required: int


@dataclass(frozen=True)
class XpCalculationResult:
    """نتيجة حساب نقاط الخبرة المطلوبة للوصول إلى المستوى الهدف."""

    current_level: int
    target_level: int
    current_xp: int
    total_xp_between_levels: int
    remaining_xp: int
    breakdown: list[LevelRequirement]


def xp_for_next_level(
    level: int,
    base_xp: float,
    mode: ScalingMode = "fixed",
    increment: float = 0.0,
    multiplier: float = 1.0,
) -> int:
    """حساب نقاط الخبرة المطلوبة للانتقال من المستوى المحدد إلى المستوى التالي.

    Args:
        level: المستوى الحالي (يجب أن يكون >= 0).
        base_xp: نقاط الخبرة الأساسية للمستوى الأول (أو الثابتة).
        mode: نظام التدرج ("fixed" أو "linear" أو "exponential").
        increment: مقدار الزيادة الثابتة في النظام الخطي.
        multiplier: معامل الضرب في النظام الأسي.

    Returns:
        عدد نقاط الخبرة المطلوبة للانتقال للمستوى التالي (عدد صحيح >= 0).
    """
    if level < 0:
        raise ValueError("المستوى يجب أن يكون 0 أو أكبر.")
    if base_xp <= 0:
        raise ValueError("نقاط الخبرة الأساسية يجب أن تكون أكبر من 0.")

    step_index = max(0, level - 1)

    if mode == "fixed":
        return round(base_xp)
    if mode == "linear":
        if increment < 0:
            raise ValueError("مقدار الزيادة لا يمكن أن يكون سالباً.")
        return round(base_xp + step_index * increment)
    if mode == "exponential":
        if multiplier <= 0:
            raise ValueError("معامل الضرب يجب أن يكون أكبر من 0.")
        return round(base_xp * (multiplier**step_index))

    raise ValueError(f"نظام غير مدعوم: {mode}")


def calculate_xp_needed(
    current_level: int,
    target_level: int,
    base_xp: float,
    current_xp: int = 0,
    mode: ScalingMode = "fixed",
    increment: float = 0.0,
    multiplier: float = 1.0,
) -> XpCalculationResult:
    """حساب إجمالي نقاط الخبرة المتبقية للوصول من المستوى الحالي إلى المستوى الهدف.

    Args:
        current_level: المستوى الحالي للاعب/المستخدم.
        target_level: المستوى المطلوب الوصول إليه.
        base_xp: نقاط الخبرة المطلوبة للمستوى (أو للمستوى الأول في الأنظمة المتدرجة).
        current_xp: نقاط الخبرة المجمعة حالياً داخل المستوى الحالي.
        mode: نظام الحساب ("fixed" أو "linear" أو "exponential").
        increment: الزيادة لكل مستوى في النظام الخطي.
        multiplier: معامل الضرب لكل مستوى في النظام الأسي.

    Returns:
        كائن XpCalculationResult يحتوي على النقاط المتبقية وتفاصيل المستويات.
    """
    if current_level < 0:
        raise ValueError("المستوى الحالي يجب أن يكون 0 أو أكبر.")
    if target_level < current_level:
        raise ValueError("المستوى المطلوب يجب أن يكون أكبر من أو يساوي المستوى الحالي.")
    if current_xp < 0:
        raise ValueError("نقاط الخبرة الحالية لا يمكن أن تكون سالبة.")

    breakdown: list[LevelRequirement] = []
    total_between = 0

    for lvl in range(current_level, target_level):
        needed = xp_for_next_level(
            level=lvl,
            base_xp=base_xp,
            mode=mode,
            increment=increment,
            multiplier=multiplier,
        )
        breakdown.append(
            LevelRequirement(from_level=lvl, to_level=lvl + 1, xp_required=needed)
        )
        total_between += needed

    remaining = max(0, total_between - current_xp)

    return XpCalculationResult(
        current_level=current_level,
        target_level=target_level,
        current_xp=current_xp,
        total_xp_between_levels=total_between,
        remaining_xp=remaining,
        breakdown=breakdown,
    )
