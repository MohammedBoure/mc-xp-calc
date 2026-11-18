"""واجهة سطر الأوامر (CLI) لبرنامج حاسبة نقاط الخبرة (Level XP Calculator)."""

import argparse
import sys

from xp_calculator import ScalingMode, XpCalculationResult, calculate_xp_needed


def _configure_utf8_io() -> None:
    """ضمان دعم اللغة العربية في الطرفية على نظام ويندوز."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")


def _prompt_int(prompt: str, default: int | None = None, min_value: int = 0) -> int:
    """طلب إدخال عدد صحيح من المستخدم مع التحقق من صحته."""
    while True:
        suffix = f" [الافتراضي: {default}]" if default is not None else ""
        raw = input(f"{prompt}{suffix}: ").strip()
        if not raw and default is not None:
            return default
        try:
            value = int(raw)
            if value < min_value:
                print(f"خطأ: يجب أن يكون الرقم {min_value} أو أكبر.")
                continue
            return value
        except ValueError:
            print("خطأ: الرجاء إدخال رقم صحيح.")


def _prompt_float(prompt: str, default: float | None = None, min_value: float = 0.0001) -> float:
    """طلب إدخال رقم عشري/صحيح من المستخدم مع التحقق من صحته."""
    while True:
        suffix = f" [الافتراضي: {default}]" if default is not None else ""
        raw = input(f"{prompt}{suffix}: ").strip()
        if not raw and default is not None:
            return default
        try:
            value = float(raw)
            if value < min_value:
                print(f"خطأ: يجب أن يكون الرقم {min_value} أو أكبر.")
                continue
            return value
        except ValueError:
            print("خطأ: الرجاء إدخال رقم صالح.")


def _prompt_mode() -> ScalingMode:
    """اختيار نظام حساب نقاط الخبرة."""
    print("\nاختر نظام حساب نقاط الخبرة (Level XP):")
    print("  1) ثابت (نفس عدد النقاط لكل مستوى)")
    print("  2) تزايد خطي (يزيد بمقدار ثابت كل مستوى)")
    print("  3) تزايد أسي (يزيد بنسبة/معامل ضرب كل مستوى)")

    choices: dict[str, ScalingMode] = {
        "1": "fixed",
        "2": "linear",
        "3": "exponential",
    }
    while True:
        choice = input("رقم الاختيار [الافتراضي: 1]: ").strip() or "1"
        if choice in choices:
            return choices[choice]
        print("خطأ: الرجاء اختيار 1 أو 2 أو 3.")


def _print_result(result: XpCalculationResult) -> None:
    """طباعة النتيجة النهائية وتفاصيل المستويات بشكل واضح."""
    print("\n" + "=" * 45)
    print(f"المستوى الحالي   : {result.current_level}")
    print(f"النقاط الحالية   : {result.current_xp:,} XP")
    print(f"المستوى المطلوب  : {result.target_level}")
    print("-" * 45)
    print(f"إجمالي نقاط المراحل : {result.total_xp_between_levels:,} XP")
    print(f"النقاط المتبقية المطلوبة للوصول : {result.remaining_xp:,} XP")
    print("=" * 45)

    if result.breakdown and len(result.breakdown) <= 20:
        print("\nتفصيل النقاط لكل مستوى:")
        for step in result.breakdown:
            print(
                f"  - من المستوى {step.from_level} إلى {step.to_level}: "
                f"{step.xp_required:,} XP"
            )
    elif len(result.breakdown) > 20:
        print(
            f"\n(تم إخفاء الجدول التفصيلي لكثرة المستويات: {len(result.breakdown)} مرحلة)"
        )


def run_interactive() -> None:
    """تشغيل الحاسبة في الوضع التفاعلي."""
    print("=== حاسبة نقاط الخبرة (Level XP Calculator) ===")
    mode = _prompt_mode()

    base_xp = _prompt_float("أدخل نقاط الخبرة للمستوى (Level XP)", min_value=0.01)
    increment = 0.0
    multiplier = 1.0

    if mode == "linear":
        increment = _prompt_float("أدخل مقدار الزيادة لكل مستوى", default=0.0, min_value=0.0)
    elif mode == "exponential":
        multiplier = _prompt_float("أدخل معامل الضرب لكل مستوى (مثلاً 1.2)", default=1.2, min_value=0.01)

    current_level = _prompt_int("أدخل مستواك الحالي", default=1, min_value=0)
    current_xp = _prompt_int("أدخل نقاط XP الحالية لديك", default=0, min_value=0)
    target_level = _prompt_int(
        "أدخل المستوى الذي تريد الوصول إليه",
        min_value=current_level,
    )

    result = calculate_xp_needed(
        current_level=current_level,
        target_level=target_level,
        base_xp=base_xp,
        current_xp=current_xp,
        mode=mode,
        increment=increment,
        multiplier=multiplier,
    )
    _print_result(result)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """تحليل معاملات سطر الأوامر عند التشغيل المباشر."""
    parser = argparse.ArgumentParser(
        description="حاسبة نقاط الخبرة (Level XP) المطلوبة للوصول إلى مستوى معين."
    )
    parser.add_argument("--level-xp", type=float, help="نقاط الخبرة للمستوى (Base/Level XP)")
    parser.add_argument("--current-level", type=int, default=1, help="المستوى الحالي (افتراضي: 1)")
    parser.add_argument("--current-xp", type=int, default=0, help="النقاط الحالية (افتراضي: 0)")
    parser.add_argument("--target-level", type=int, help="المستوى المطلوب الوصول إليه")
    parser.add_argument(
        "--mode",
        choices=["fixed", "linear", "exponential"],
        default="fixed",
        help="نظام التدرج: fixed أو linear أو exponential",
    )
    parser.add_argument("--increment", type=float, default=0.0, help="الزيادة الخطية لكل مستوى")
    parser.add_argument("--multiplier", type=float, default=1.0, help="معامل الضرب الأسي لكل مستوى")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """نقطة الدخول الرئيسية للبرنامج."""
    _configure_utf8_io()
    args = parse_args(argv)

    if args.level_xp is not None and args.target_level is not None:
        try:
            result = calculate_xp_needed(
                current_level=args.current_level,
                target_level=args.target_level,
                base_xp=args.level_xp,
                current_xp=args.current_xp,
                mode=args.mode,
                increment=args.increment,
                multiplier=args.multiplier,
            )
        except ValueError as exc:
            print(f"خطأ: {exc}", file=sys.stderr)
            return 1
        _print_result(result)
        return 0

    try:
        run_interactive()
    except (KeyboardInterrupt, EOFError):
        print("\nتم إنهاء البرنامج.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
