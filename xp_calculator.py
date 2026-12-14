"""Official Minecraft experience points (XP) calculator."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MinecraftXpResult:
    """Result of calculating the XP difference between two Minecraft levels."""

    current_level: int
    target_level: int
    current_total_xp: int
    target_total_xp: int
    xp_difference: int


def minecraft_total_xp(level: int) -> int:
    """Calculate cumulative total XP from level 0 up to the given level."""
    if level < 0:
        raise ValueError("Level must be 0 or greater.")
    if level <= 16:
        return level * level + 6 * level
    if level <= 31:
        return (5 * level * level - 81 * level) // 2 + 360
    return (9 * level * level - 325 * level) // 2 + 2220


def calculate_minecraft_xp(
    current_level: int,
    target_level: int,
) -> MinecraftXpResult:
    """Calculate the XP required (or lost when decreasing) between two Minecraft levels."""
    if current_level < 0 or target_level < 0:
        raise ValueError("Level must be 0 or greater.")

    current_total = minecraft_total_xp(current_level)
    target_total = minecraft_total_xp(target_level)

    return MinecraftXpResult(
        current_level=current_level,
        target_level=target_level,
        current_total_xp=current_total,
        target_total_xp=target_total,
        xp_difference=target_total - current_total,
    )
