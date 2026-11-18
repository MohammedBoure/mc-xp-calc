"""اختبارات وحدة لحاسبة نقاط الخبرة."""

import unittest

from xp_calculator import calculate_xp_needed, xp_for_next_level


class TestXpCalculator(unittest.TestCase):
    """مجموعة اختبارات لدوال حساب نقاط الخبرة."""

    def test_fixed_mode_from_level_1(self) -> None:
        result = calculate_xp_needed(
            current_level=1,
            target_level=5,
            base_xp=100,
            current_xp=0,
            mode="fixed",
        )
        self.assertEqual(result.total_xp_between_levels, 400)
        self.assertEqual(result.remaining_xp, 400)
        self.assertEqual(len(result.breakdown), 4)

    def test_fixed_mode_with_current_xp(self) -> None:
        result = calculate_xp_needed(
            current_level=3,
            target_level=6,
            base_xp=250,
            current_xp=120,
            mode="fixed",
        )
        self.assertEqual(result.total_xp_between_levels, 750)
        self.assertEqual(result.remaining_xp, 630)

    def test_remaining_xp_clamped_to_zero_when_current_xp_exceeds(self) -> None:
        result = calculate_xp_needed(
            current_level=1,
            target_level=2,
            base_xp=100,
            current_xp=150,
            mode="fixed",
        )
        self.assertEqual(result.remaining_xp, 0)

    def test_same_current_and_target_level(self) -> None:
        result = calculate_xp_needed(
            current_level=5,
            target_level=5,
            base_xp=100,
            current_xp=40,
            mode="fixed",
        )
        self.assertEqual(result.total_xp_between_levels, 0)
        self.assertEqual(result.remaining_xp, 0)
        self.assertEqual(result.breakdown, [])

    def test_linear_mode(self) -> None:
        # Level 1->2: 100, Level 2->3: 150, Level 3->4: 200 => Total 450
        result = calculate_xp_needed(
            current_level=1,
            target_level=4,
            base_xp=100,
            current_xp=50,
            mode="linear",
            increment=50,
        )
        self.assertEqual([step.xp_required for step in result.breakdown], [100, 150, 200])
        self.assertEqual(result.total_xp_between_levels, 450)
        self.assertEqual(result.remaining_xp, 400)

    def test_exponential_mode(self) -> None:
        # Level 1->2: 100, Level 2->3: 200, Level 3->4: 400 => Total 700
        result = calculate_xp_needed(
            current_level=1,
            target_level=4,
            base_xp=100,
            current_xp=0,
            mode="exponential",
            multiplier=2.0,
        )
        self.assertEqual([step.xp_required for step in result.breakdown], [100, 200, 400])
        self.assertEqual(result.remaining_xp, 700)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            calculate_xp_needed(current_level=5, target_level=3, base_xp=100)
        with self.assertRaises(ValueError):
            calculate_xp_needed(current_level=1, target_level=2, base_xp=0)
        with self.assertRaises(ValueError):
            calculate_xp_needed(current_level=1, target_level=2, base_xp=100, current_xp=-1)
        with self.assertRaises(ValueError):
            xp_for_next_level(level=1, base_xp=100, mode="linear", increment=-10)
        with self.assertRaises(ValueError):
            xp_for_next_level(level=1, base_xp=100, mode="exponential", multiplier=0)


if __name__ == "__main__":
    unittest.main()
