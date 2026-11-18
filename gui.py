"""الواجهة الرسومية البسيطة لحاسبة نقاط الخبرة في ماين كرافت (PySide6)."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from xp_calculator import calculate_minecraft_xp, minecraft_xp_to_next_level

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
}
QFrame#ResultCard {
    background-color: #18231B;
    border: 1px solid #2F5233;
    border-radius: 8px;
}
QFrame#ResultCard QLabel {
    border: none;
    background: transparent;
}
QLabel#PageTitle {
    font-size: 20px;
    font-weight: 700;
    color: #F8FAFC;
}
QLabel#PageSubtitle {
    font-size: 13px;
    color: #94A3B8;
}
QLabel#ResultLabel {
    font-size: 13px;
    font-weight: 600;
    color: #94A3B8;
}
QLabel#ResultValue {
    font-size: 26px;
    font-weight: 700;
    color: #74D12C;
}
QLabel#ResultMeta {
    font-size: 12px;
    color: #94A3B8;
}
QLabel#HintLabel {
    font-size: 12px;
    color: #94A3B8;
}
QLabel#ErrorBanner {
    background-color: #2B1719;
    color: #FCA5A5;
    border: 1px solid #7F1D1D;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    font-weight: 600;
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
    padding: 0 18px;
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
    padding: 0 16px;
}
QPushButton#SecondaryBtn:hover {
    background-color: #262E37;
    border-color: #475569;
}
QTableWidget#BreakdownTable {
    background-color: #1C2229;
    alternate-background-color: #181D23;
    border: 1px solid #2A333D;
    border-radius: 8px;
    color: #E2E8F0;
    font-size: 13px;
    outline: none;
}
QTableWidget#BreakdownTable::item {
    padding: 6px 10px;
    border-bottom: 1px solid #242C35;
}
QTableWidget#BreakdownTable::item:selected {
    background-color: #243827;
    color: #F8FAFC;
}
QHeaderView::section {
    background-color: #181D23;
    color: #94A3B8;
    border: none;
    border-bottom: 1px solid #2A333D;
    padding: 0 10px;
    font-size: 12px;
    font-weight: 700;
}
"""


class MinecraftXpWindow(QMainWindow):
    """النافذة الرئيسية البسيطة لحاسبة XP ماين كرافت."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("حاسبة XP ماين كرافت")
        self.resize(500, 620)
        self.setMinimumSize(440, 540)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        self._setup_ui()
        self._calculate()

    def _setup_ui(self) -> None:
        """بناء عناصر الواجهة."""
        root = QWidget()
        root.setObjectName("CentralRoot")
        self.setCentralWidget(root)

        layout = QVBoxLayout(root)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # العنوان
        title = QLabel("حاسبة XP ماين كرافت")
        title.setObjectName("PageTitle")
        subtitle = QLabel("أدخل مستواك الحالي والمستوى المطلوب لمعرفة نقاط الخبرة اللازمة")
        subtitle.setObjectName("PageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # بطاقة الإدخال
        layout.addWidget(self._build_input_card())

        # بطاقة النتيجة
        layout.addWidget(self._build_result_card())

        # جدول المراحل
        self.table = QTableWidget(0, 3)
        self.table.setObjectName("BreakdownTable")
        self.table.setHorizontalHeaderLabels(["من المستوى", "إلى المستوى", "النقاط المطلوبة"])
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(36)
        self.table.horizontalHeader().setFixedHeight(36)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setMinimumSectionSize(100)

        layout.addWidget(self.table, 1)

    def _build_input_card(self) -> QFrame:
        """إنشاء بطاقة إدخال المستويات."""
        card = QFrame()
        card.setObjectName("CardPanel")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.current_level_input = QSpinBox()
        self.current_level_input.setFixedHeight(36)
        self.current_level_input.setRange(0, 10_000)
        self.current_level_input.setValue(0)
        self.current_level_input.valueChanged.connect(self._calculate)

        self.current_xp_input = QSpinBox()
        self.current_xp_input.setFixedHeight(36)
        self.current_xp_input.setRange(0, 1_000_000_000)
        self.current_xp_input.setValue(0)
        self.current_xp_input.valueChanged.connect(self._calculate)

        self.target_level_input = QSpinBox()
        self.target_level_input.setFixedHeight(36)
        self.target_level_input.setRange(0, 10_000)
        self.target_level_input.setValue(30)
        self.target_level_input.valueChanged.connect(self._calculate)

        self.bar_hint = QLabel("سعة شريط المستوى الحالي: 7 XP")
        self.bar_hint.setObjectName("HintLabel")

        form.addRow("المستوى الحالي:", self.current_level_input)
        form.addRow("XP الحالية في الشريط:", self.current_xp_input)
        form.addRow("", self.bar_hint)
        form.addRow("المستوى المطلوب:", self.target_level_input)
        card_layout.addLayout(form)

        self.error_banner = QLabel()
        self.error_banner.setObjectName("ErrorBanner")
        self.error_banner.setWordWrap(True)
        self.error_banner.setVisible(False)
        card_layout.addWidget(self.error_banner)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.calc_btn = QPushButton("احسب النقاط")
        self.calc_btn.setObjectName("PrimaryBtn")
        self.calc_btn.setFixedHeight(36)
        self.calc_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.calc_btn.clicked.connect(self._calculate)

        self.reset_btn = QPushButton("إعادة ضبط")
        self.reset_btn.setObjectName("SecondaryBtn")
        self.reset_btn.setFixedHeight(36)
        self.reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.clicked.connect(self._reset_fields)

        btn_row.addWidget(self.calc_btn, 2)
        btn_row.addWidget(self.reset_btn, 1)
        card_layout.addLayout(btn_row)

        return card

    def _build_result_card(self) -> QFrame:
        """إنشاء بطاقة عرض النتيجة النهائية."""
        card = QFrame()
        card.setObjectName("ResultCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(4)

        lbl = QLabel("النقاط المتبقية المطلوبة للوصول")
        lbl.setObjectName("ResultLabel")

        self.result_value = QLabel("0 XP")
        self.result_value.setObjectName("ResultValue")

        self.result_meta = QLabel("إجمالي نقاط المستوى المطلوب: 0 XP")
        self.result_meta.setObjectName("ResultMeta")

        layout.addWidget(lbl)
        layout.addWidget(self.result_value)
        layout.addWidget(self.result_meta)
        return card

    def _reset_fields(self) -> None:
        """إرجاع القيم الافتراضية."""
        self.current_level_input.setValue(0)
        self.current_xp_input.setValue(0)
        self.target_level_input.setValue(30)
        self._calculate()

    def _calculate(self) -> None:
        """حساب النقاط وتحديث الواجهة."""
        current_level = self.current_level_input.value()
        current_xp = self.current_xp_input.value()
        target_level = self.target_level_input.value()

        next_bar_xp = minecraft_xp_to_next_level(current_level)
        self.bar_hint.setText(f"سعة شريط المستوى {current_level}: {next_bar_xp:,} XP")

        try:
            result = calculate_minecraft_xp(
                current_level=current_level,
                target_level=target_level,
                current_xp_in_bar=current_xp,
            )
        except ValueError as exc:
            self.error_banner.setText(str(exc))
            self.error_banner.setVisible(True)
            return

        self.error_banner.setVisible(False)
        self.result_value.setText(f"{result.remaining_xp:,} XP")
        self.result_meta.setText(
            f"إجمالي نقاط المستوى {target_level}: {result.target_total_xp:,} XP  |  "
            f"نقاطك الحالية: {result.current_total_xp:,} XP"
        )

        self.table.setRowCount(len(result.breakdown))
        for row_idx, step in enumerate(result.breakdown):
            from_item = QTableWidgetItem(str(step.from_level))
            from_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            to_item = QTableWidgetItem(str(step.to_level))
            to_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            xp_item = QTableWidgetItem(f"{step.xp_required:,} XP")
            xp_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            self.table.setItem(row_idx, 0, from_item)
            self.table.setItem(row_idx, 1, to_item)
            self.table.setItem(row_idx, 2, xp_item)


def launch_gui() -> int:
    """تشغيل التطبيق الرسومي."""
    app = QApplication.instance() or QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(MINECRAFT_THEME)

    window = MinecraftXpWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(launch_gui())
