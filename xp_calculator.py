"""حاسبة نقاط الخبرة (XP) الرسمية للعبة ماين كرافت (Minecraft)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LevelRequirement:
    """يمثل نقاط الخبرة المطلوبة للانتقال من مستوى إلى المستوى التالي."""

    from_level: int
    to_level: int
    xp_required: int


@dataclass(frozen=True)
class MinecraftXpResult:
    """نتيجة حساب نقاط الخبرة في ماين كرافت."""

    current_level: int
    target_level: int
    current_xp_in_bar: int
    current_total_xp: int
    target_total_xp: int
    remaining_xp: int
    breakdown: list[LevelRequirement]


def minecraft_xp_to_next_level(level: int) -> int:
    """حساب نقاط الخبرة المطلوبة للانتقال من المستوى الحالي إلى المستوى التالي في ماين كرافت."""
    if level < 0:
        raise ValueError("المستوى يجب أن يكون 0 أو أكبر.")
    if level <= 15:
        return 2 * level + 7
    if level <= 30:
        return 5 * level - 38
    return 9 * level - 158


def minecraft_total_xp(level: int) -> int:
    """حساب إجمالي نقاط الخبرة التراكمية من المستوى 0 حتى المستوى المحدد."""
    if level < 0:
        raise ValueError("المستوى يجب أن يكون 0 أو أكبر.")
    if level <= 16:
        return level * level + 6 * level
    if level <= 31:
        return (5 * level * level - 81 * level) // 2 + 360
    return (9 * level * level - 325 * level) // 2 + 2220


def calculate_minecraft_xp(
    current_level: int,
    target_level: int,
    current_xp_in_bar: int = 0,
) -> MinecraftXpResult:
    """حساب نقاط الخبرة المتبقية للوصول إلى المستوى المطلوب في ماين كرافت.

    Args:
        current_level: المستوى الحالي للاعب (>= 0).
        target_level: المستوى المطلوب الوصول إليه (>= current_level).
        current_xp_in_bar: النقاط المجمعة حالياً داخل شريط المستوى الحالي (>= 0).

    Returns:
        كائن MinecraftXpResult يحتوي على النقاط المطلوبة وتفاصيل المراحل.
    """
    if current_level < 0:
        raise ValueError("المستوى الحالي يجب أن يكون 0 أو أكبر.")
    if target_level < current_level:
        raise ValueError("المستوى المطلوب يجب أن يكون أكبر من أو يساوي المستوى الحالي.")
    if current_xp_in_bar < 0:
        raise ValueError("نقاط الخبرة الحالية لا يمكن أن تكون سالبة.")

    base_total = minecraft_total_xp(current_level)
    current_total = base_total + current_xp_in_bar
    target_total = minecraft_total_xp(target_level)
    remaining = max(0, target_total - current_total)

    breakdown = [
        LevelRequirement(
            from_level=lvl,
            to_level=lvl + 1,
            xp_required=minecraft_xp_to_next_level(lvl),
        )
        for lvl in range(current_level, target_level)
    ]

    return MinecraftXpResult(
        current_level=current_level,
        target_level=target_level,
        current_xp_in_bar=current_xp_in_bar,
        current_total_xp=current_total,
        target_total_xp=target_total,
        remaining_xp=remaining,
        breakdown=breakdown,
    )
