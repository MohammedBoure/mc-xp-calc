"""Simple PySide6 GUI for the Minecraft XP Calculator."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from xp_calculator import calculate_minecraft_xp

MINECRAFT_THEME = """
QMainWindow {
    background-color: #14181D;
}
QWidget#CentralRoot {
    background-color: #14181D;
    color: #E2E8F0;
}
QFrame#CardPanel {
    background-color: #1C2229;
    border: 1px solid #2A333D;
    border-radius: 8px;
}
QFrame#CardPanel QLabel {
    border: none;
    background: transparent;
    color: #CBD5E1;
    font-size: 13px;
}
QFrame#ResultCard {
    background-color: #18231B;
    border: 1px solid #2F5233;
    border-radius: 8px;
}
QFrame#ResultCard[negative="true"] {
    background-color: #261A1B;
    border: 1px solid #6B2D32;
}
QFrame#ResultCard QLabel {
    border: none;
    background: transparent;
}
QLabel#PageTitle {
    font-size: 18px;
    font-weight: 700;
    color: #F8FAFC;
}
QLabel#ResultLabel {
    font-size: 12px;
    font-weight: 600;
    color: #94A3B8;
}
QLabel#ResultValue {
    font-size: 28px;
    font-weight: 700;
    color: #74D12C;
}
QLabel#ResultValue[negative="true"] {
    color: #F87171;
}
QLabel#ResultMeta {
    font-size: 12px;
    color: #94A3B8;
}
QSpinBox {
    background-color: #14181D;
    color: #F8FAFC;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 0 10px;
    font-size: 14px;
}
QSpinBox:focus {
    border: 1.5px solid #74D12C;
}
QPushButton#PrimaryBtn {
    background-color: #74D12C;
    color: #0F172A;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    padding: 0 16px;
}
QPushButton#PrimaryBtn:hover {
    background-color: #84E03A;
}
QPushButton#SecondaryBtn {
    background-color: #1C2229;
    color: #CBD5E1;
    border: 1px solid #334155;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    padding: 0 14px;
}
QPushButton#SecondaryBtn:hover {
    background-color: #262E37;
    border-color: #475569;
}
"""


class MinecraftXpWindow(QMainWindow):
    """Main window for the Minecraft XP Calculator."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Minecraft XP Calculator")
        self.resize(420, 350)
        self.setMinimumSize(380, 320)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        self._setup_ui()
        self._calculate()

    def _setup_ui(self) -> None:
        """Build the user interface widgets."""
        root = QWidget()
        root.setObjectName("CentralRoot")
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        title = QLabel("Minecraft XP Calculator")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        layout.addWidget(self._build_input_card())
        layout.addWidget(self._build_result_card())
        layout.addStretch(1)

    def _build_input_card(self) -> QFrame:
        """Create the level input card."""
        card = QFrame()
        card.setObjectName("CardPanel")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        self.current_level_input = QSpinBox()
        self.current_level_input.setFixedHeight(36)
        self.current_level_input.setRange(0, 10_000)
        self.current_level_input.setValue(0)
        self.current_level_input.valueChanged.connect(self._calculate)

        self.target_level_input = QSpinBox()
        self.target_level_input.setFixedHeight(36)
        self.target_level_input.setRange(0, 10_000)
        self.target_level_input.setValue(30)
        self.target_level_input.valueChanged.connect(self._calculate)

        form.addRow("Current Level:", self.current_level_input)
        form.addRow("Target Level:", self.target_level_input)
        card_layout.addLayout(form)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.calc_btn = QPushButton("Calculate")
        self.calc_btn.setObjectName("PrimaryBtn")
        self.calc_btn.setFixedHeight(36)
        self.calc_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.calc_btn.clicked.connect(self._calculate)

        self.reset_btn = QPushButton("Reset")
        self.reset_btn.setObjectName("SecondaryBtn")
        self.reset_btn.setFixedHeight(36)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_fields)

        btn_row.addWidget(self.calc_btn, 2)
        btn_row.addWidget(self.reset_btn, 1)
        card_layout.addLayout(btn_row)

        return card

    def _build_result_card(self) -> QFrame:
        """Create the result display card."""
        self.result_card = QFrame()
        self.result_card.setObjectName("ResultCard")
        layout = QVBoxLayout(self.result_card)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        self.result_label = QLabel("XP Required")
        self.result_label.setObjectName("ResultLabel")

        self.result_value = QLabel("0 XP")
        self.result_value.setObjectName("ResultValue")

        self.result_meta = QLabel("")
        self.result_meta.setObjectName("ResultMeta")

        layout.addWidget(self.result_label)
        layout.addWidget(self.result_value)
        layout.addWidget(self.result_meta)
        return self.result_card

    def _reset_fields(self) -> None:
        """Reset input fields to their default values."""
        self.current_level_input.setValue(0)
        self.target_level_input.setValue(30)
        self._calculate()

    def _calculate(self) -> None:
        """Calculate the XP difference and update the result display."""
        result = calculate_minecraft_xp(
            current_level=self.current_level_input.value(),
            target_level=self.target_level_input.value(),
        )

        diff = result.xp_difference
        is_negative = diff < 0

        if diff > 0:
            self.result_label.setText("XP Required to Reach Target")
            self.result_value.setText(f"+{diff:,} XP")
        elif diff < 0:
            self.result_label.setText("Difference (Level Decrease)")
            self.result_value.setText(f"{diff:,} XP")
        else:
            self.result_label.setText("Difference")
            self.result_value.setText("0 XP")

        self.result_card.setProperty("negative", is_negative)
        self.result_value.setProperty("negative", is_negative)
        self.result_card.style().unpolish(self.result_card)
        self.result_card.style().polish(self.result_card)
        self.result_value.style().unpolish(self.result_value)
        self.result_value.style().polish(self.result_value)

        self.result_meta.setText(
            f"Level {result.current_level}: {result.current_total_xp:,} XP  |  "
            f"Level {result.target_level}: {result.target_total_xp:,} XP"
        )


def launch_gui() -> int:
    """Launch the GUI application."""
    app = QApplication.instance() or QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(MINECRAFT_THEME)

    window = MinecraftXpWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(launch_gui())
