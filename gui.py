"""الواجهة الرسومية لبرنامج حاسبة نقاط الخبرة باستخدام PySide6."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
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

from xp_calculator import ScalingMode, calculate_xp_needed

APP_STYLESHEET = """
QMainWindow {
    background-color: #F4F6F9;
}
QWidget#CentralRoot {
    background-color: #F4F6F9;
    color: #0F172A;
}
QFrame#CardPanel {
    background-color: #FFFFFF;
    border: 1px solid #DDE3EA;
    border-radius: 8px;
}
QFrame#CardPanel QLabel {
    border: none;
    background: transparent;
    color: #334155;
}
QFrame#KpiPrimaryCard {
    background-color: #F0FDFA;
    border: 1px solid #CCFBF1;
    border-radius: 8px;
}
QFrame#KpiPrimaryCard QLabel {
    border: none;
    background: transparent;
}
QFrame#KpiSecondaryCard {
    background-color: #FFFFFF;
    border: 1px solid #DDE3EA;
    border-radius: 8px;
}
QFrame#KpiSecondaryCard QLabel {
    border: none;
    background: transparent;
}
QLabel#PageTitle {
    font-size: 20px;
    font-weight: 700;
    color: #0F172A;
}
QLabel#PageSubtitle {
    font-size: 13px;
    color: #64748B;
}
QLabel#SectionTitle {
    font-size: 15px;
    font-weight: 700;
    color: #0F172A;
}
QLabel#KpiLabel {
    font-size: 12px;
    font-weight: 600;
    color: #64748B;
}
QLabel#KpiPrimaryValue {
    font-size: 22px;
    font-weight: 700;
    color: #0E7471;
}
QLabel#KpiSecondaryValue {
    font-size: 22px;
    font-weight: 700;
    color: #0F172A;
}
QLabel#ErrorBanner {
    background-color: #FEF2F2;
    color: #B91C1C;
    border: 1px solid #FECACA;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    font-weight: 600;
}
QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 0 10px;
    font-size: 13px;
}
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1.5px solid #0E7471;
}
QComboBox:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {
    background-color: #F1F5F9;
    color: #64748B;
    border: 1px solid #E2E8F0;
}
QPushButton#PrimaryBtn {
    background-color: #0E7471;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 700;
    padding: 0 18px;
}
QPushButton#PrimaryBtn:hover {
    background-color: #0A5C59;
}
QPushButton#PrimaryBtn:disabled {
    background-color: #F1F5F9;
    color: #64748B;
    border: 1px solid #E2E8F0;
}
QPushButton#SecondaryBtn {
    background-color: #FFFFFF;
    color: #334155;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    font-size: 13px;
    font-weight: 600;
    padding: 0 16px;
}
QPushButton#SecondaryBtn:hover {
    background-color: #F8FAFC;
    border-color: #94A3B8;
}
QTableWidget#BreakdownTable {
    background-color: #FFFFFF;
    alternate-background-color: #F8FAFC;
    border: 1px solid #DDE3EA;
    border-radius: 6px;
    color: #0F172A;
    font-size: 13px;
    outline: none;
}
QTableWidget#BreakdownTable::item {
    padding: 6px 10px;
    border-bottom: 1px solid #F1F5F9;
}
QTableWidget#BreakdownTable::item:selected {
    background-color: #E6F4F1;
    color: #0F172A;
}
QHeaderView::section {
    background-color: #F8FAFC;
    color: #475569;
    border: none;
    border-bottom: 1px solid #DDE3EA;
    padding: 0 10px;
    font-size: 12px;
    font-weight: 700;
}
"""


class XpCalculatorWindow(QMainWindow):
    """النافذة الرئيسية لحاسبة نقاط الخبرة."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("حاسبة نقاط الخبرة (Level XP)")
        self.resize(920, 580)
        self.setMinimumSize(780, 500)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        self._setup_ui()
        self._on_mode_changed()
        self._calculate()

    def _setup_ui(self) -> None:
        """بناء عناصر الواجهة وتنسيقها."""
        root = QWidget()
        root.setObjectName("CentralRoot")
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(16)

        # رأس الصفحة
        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)
        title = QLabel("حاسبة نقاط الخبرة (Level XP)")
        title.setObjectName("PageTitle")
        subtitle = QLabel(
            "أدخل نقاط المستوى ومستواك الحالي والمستوى المطلوب لمعرفة النقاط اللازمة للوصول."
        )
        subtitle.setObjectName("PageSubtitle")
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        main_layout.addLayout(header_layout)

        # المحتوى الرئيسي: لوحة الإدخال + لوحة النتائج
        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)
        content_layout.addWidget(self._build_input_card(), 4)
        content_layout.addWidget(self._build_result_panel(), 5)
        main_layout.addLayout(content_layout, 1)

    def _build_input_card(self) -> QFrame:
        """إنشاء بطاقة إدخال البيانات."""
        card = QFrame()
        card.setObjectName("CardPanel")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        section_title = QLabel("بيانات الحساب")
        section_title.setObjectName("SectionTitle")
        layout.addWidget(section_title)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.mode_combo = QComboBox()
        self.mode_combo.setFixedHeight(36)
        self.mode_combo.addItem("ثابت (نفس النقاط لكل مستوى)", "fixed")
        self.mode_combo.addItem("تزايد خطي (زيادة ثابتة كل مستوى)", "linear")
        self.mode_combo.addItem("تزايد أسي (نسبة ضرب كل مستوى)", "exponential")
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)

        self.base_xp_input = QDoubleSpinBox()
        self.base_xp_input.setFixedHeight(36)
        self.base_xp_input.setRange(1.0, 1_000_000_000.0)
        self.base_xp_input.setDecimals(0)
        self.base_xp_input.setValue(100.0)

        self.increment_label = QLabel("الزيادة لكل مستوى:")
        self.increment_input = QDoubleSpinBox()
        self.increment_input.setFixedHeight(36)
        self.increment_input.setRange(0.0, 1_000_000_000.0)
        self.increment_input.setDecimals(0)
        self.increment_input.setValue(50.0)

        self.multiplier_label = QLabel("معامل الضرب:")
        self.multiplier_input = QDoubleSpinBox()
        self.multiplier_input.setFixedHeight(36)
        self.multiplier_input.setRange(0.1, 100.0)
        self.multiplier_input.setDecimals(2)
        self.multiplier_input.setSingleStep(0.1)
        self.multiplier_input.setValue(1.20)

        self.current_level_input = QSpinBox()
        self.current_level_input.setFixedHeight(36)
        self.current_level_input.setRange(0, 10_000)
        self.current_level_input.setValue(1)

        self.current_xp_input = QSpinBox()
        self.current_xp_input.setFixedHeight(36)
        self.current_xp_input.setRange(0, 1_000_000_000)
        self.current_xp_input.setValue(0)

        self.target_level_input = QSpinBox()
        self.target_level_input.setFixedHeight(36)
        self.target_level_input.setRange(0, 10_000)
        self.target_level_input.setValue(5)

        form.addRow("نظام الحساب:", self.mode_combo)
        form.addRow("نقاط المستوى (Level XP):", self.base_xp_input)
        form.addRow(self.increment_label, self.increment_input)
        form.addRow(self.multiplier_label, self.multiplier_input)
        form.addRow("المستوى الحالي:", self.current_level_input)
        form.addRow("النقاط الحالية (XP):", self.current_xp_input)
        form.addRow("المستوى المطلوب:", self.target_level_input)
        layout.addLayout(form)

        self.error_banner = QLabel()
        self.error_banner.setObjectName("ErrorBanner")
        self.error_banner.setWordWrap(True)
        self.error_banner.setVisible(False)
        layout.addWidget(self.error_banner)

        layout.addStretch(1)

        # أزرار الإجراءات
        buttons_row = QHBoxLayout()
        buttons_row.setSpacing(10)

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

        buttons_row.addWidget(self.calc_btn, 2)
        buttons_row.addWidget(self.reset_btn, 1)
        layout.addLayout(buttons_row)

        return card

    def _build_result_panel(self) -> QFrame:
        """إنشاء لوحة النتائج وجدول تفاصيل المستويات."""
        panel = QFrame()
        panel.setObjectName("CardPanel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        section_title = QLabel("النتيجة والتفاصيل")
        section_title.setObjectName("SectionTitle")
        layout.addWidget(section_title)

        # بطاقات المؤشرات (KPI Cards)
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)

        remaining_card = QFrame()
        remaining_card.setObjectName("KpiPrimaryCard")
        remaining_card.setMaximumHeight(86)
        rem_layout = QVBoxLayout(remaining_card)
        rem_layout.setContentsMargins(16, 12, 16, 12)
        rem_layout.setSpacing(4)
        rem_lbl = QLabel("النقاط المتبقية المطلوبة")
        rem_lbl.setObjectName("KpiLabel")
        self.remaining_value = QLabel("0 XP")
        self.remaining_value.setObjectName("KpiPrimaryValue")
        rem_layout.addWidget(rem_lbl)
        rem_layout.addWidget(self.remaining_value)

        total_card = QFrame()
        total_card.setObjectName("KpiSecondaryCard")
        total_card.setMaximumHeight(86)
        tot_layout = QVBoxLayout(total_card)
        tot_layout.setContentsMargins(16, 12, 16, 12)
        tot_layout.setSpacing(4)
        tot_lbl = QLabel("إجمالي نقاط المراحل")
        tot_lbl.setObjectName("KpiLabel")
        self.total_value = QLabel("0 XP")
        self.total_value.setObjectName("KpiSecondaryValue")
        tot_layout.addWidget(tot_lbl)
        tot_layout.addWidget(self.total_value)

        kpi_row.addWidget(remaining_card, 1)
        kpi_row.addWidget(total_card, 1)
        layout.addLayout(kpi_row)

        # جدول تفصيل المستويات
        self.table = QTableWidget(0, 3)
        self.table.setObjectName("BreakdownTable")
        self.table.setHorizontalHeaderLabels(["من المستوى", "إلى المستوى", "النقاط المطلوبة (XP)"])
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)
        self.table.horizontalHeader().setFixedHeight(38)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setMinimumSectionSize(110)

        layout.addWidget(self.table, 1)
        return panel

    def _on_mode_changed(self) -> None:
        """إظهار الحقول المناسبة لنظام التدرج المختار."""
        mode: ScalingMode = self.mode_combo.currentData()
        is_linear = mode == "linear"
        is_exp = mode == "exponential"

        self.increment_label.setVisible(is_linear)
        self.increment_input.setVisible(is_linear)
        self.multiplier_label.setVisible(is_exp)
        self.multiplier_input.setVisible(is_exp)

    def _reset_fields(self) -> None:
        """إعادة تعيين المدخلات للقيم الافتراضية."""
        self.mode_combo.setCurrentIndex(0)
        self.base_xp_input.setValue(100.0)
        self.increment_input.setValue(50.0)
        self.multiplier_input.setValue(1.20)
        self.current_level_input.setValue(1)
        self.current_xp_input.setValue(0)
        self.target_level_input.setValue(5)
        self._calculate()

    def _calculate(self) -> None:
        """حساب النقاط وتحديث بطاقات النتائج والجدول."""
        mode: ScalingMode = self.mode_combo.currentData()
        try:
            result = calculate_xp_needed(
                current_level=self.current_level_input.value(),
                target_level=self.target_level_input.value(),
                base_xp=self.base_xp_input.value(),
                current_xp=self.current_xp_input.value(),
                mode=mode,
                increment=self.increment_input.value(),
                multiplier=self.multiplier_input.value(),
            )
        except ValueError as exc:
            self.error_banner.setText(str(exc))
            self.error_banner.setVisible(True)
            return

        self.error_banner.setVisible(False)
        self.remaining_value.setText(f"{result.remaining_xp:,} XP")
        self.total_value.setText(f"{result.total_xp_between_levels:,} XP")

        self.table.setRowCount(len(result.breakdown))
        for row_idx, step in enumerate(result.breakdown):
            from_item = QTableWidgetItem(str(step.from_level))
            from_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            to_item = QTableWidgetItem(str(step.to_level))
            to_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            xp_item = QTableWidgetItem(f"{step.xp_required:,}")
            xp_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            self.table.setItem(row_idx, 0, from_item)
            self.table.setItem(row_idx, 1, to_item)
            self.table.setItem(row_idx, 2, xp_item)


def launch_gui() -> int:
    """تشغيل التطبيق الرسومي."""
    app = QApplication.instance() or QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(APP_STYLESHEET)

    window = XpCalculatorWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(launch_gui())
