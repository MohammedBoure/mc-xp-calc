"""حاسبة نقاط الخبرة (XP) الرسمية للعبة ماين كرافت (Minecraft)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MinecraftXpResult:
    """نتيجة حساب الفارق في نقاط الخبرة بين مستويين في ماين كرافت."""

    current_level: int
    target_level: int
    current_total_xp: int
    target_total_xp: int
    xp_difference: int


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
) -> MinecraftXpResult:
    """حساب نقاط الخبرة المطلوبة (أو المفقودة عند النزول) بين مستويين في ماين كرافت."""
    if current_level < 0 or target_level < 0:
        raise ValueError("المستوى يجب أن يكون 0 أو أكبر.")

    current_total = minecraft_total_xp(current_level)
    target_total = minecraft_total_xp(target_level)

    return MinecraftXpResult(
        current_level=current_level,
        target_level=target_level,
        current_total_xp=current_total,
        target_total_xp=target_total,
        xp_difference=target_total - current_total,
    )
