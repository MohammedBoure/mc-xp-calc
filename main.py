"""نقطة الدخول الرئيسية لحاسبة XP ماين كرافت."""

import argparse
import sys

from xp_calculator import MinecraftXpResult, calculate_minecraft_xp


def _configure_utf8_io() -> None:
    """ضمان دعم اللغة العربية في الطرفية على نظام ويندوز."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def _print_result(result: MinecraftXpResult) -> None:
    """طباعة النتيجة في سطر الأوامر."""
    print(f"المستوى الحالي  : {result.current_level} ({result.current_xp_in_bar:,} XP في الشريط)")
    print(f"المستوى المطلوب : {result.target_level}")
    print(f"النقاط المتبقية المطلوبة : {result.remaining_xp:,} XP")
    print(f"إجمالي نقاط المستوى {result.target_level}: {result.target_total_xp:,} XP")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """تحليل معاملات سطر الأوامر."""
    parser = argparse.ArgumentParser(description="حاسبة نقاط الخبرة (XP) في ماين كرافت.")
    parser.add_argument("--current-level", type=int, default=0, help="المستوى الحالي (افتراضي: 0)")
    parser.add_argument("--current-xp", type=int, default=0, help="XP الحالية في الشريط (افتراضي: 0)")
    parser.add_argument("--target-level", type=int, help="المستوى المطلوب الوصول إليه")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """نقطة الدخول الرئيسية للبرنامج."""
    _configure_utf8_io()
    args = parse_args(argv)

    if args.target_level is not None:
        try:
            result = calculate_minecraft_xp(
                current_level=args.current_level,
                target_level=args.target_level,
                current_xp_in_bar=args.current_xp,
            )
        except ValueError as exc:
            print(f"خطأ: {exc}", file=sys.stderr)
            return 1
        _print_result(result)
        return 0

    from gui import launch_gui

    return launch_gui()


if __name__ == "__main__":
    raise SystemExit(main())
