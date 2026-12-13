"""Componentes visuales reutilizables para Deb11 Optimizer."""

from typing import Callable

from PyQt6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, pyqtProperty, pyqtSignal
from PyQt6.QtGui import QColor, QPainter
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from deb11_optimizer.tweaks import OptimizationProfile, TweakItem


class ToggleSwitch(QWidget):
    """Interruptor visual animado (activar / desactivar) accesible para principiantes."""

    toggled_by_user = pyqtSignal(bool)

    def __init__(self, checked: bool = False, parent: QWidget = None) -> None:
        super().__init__(parent)
        self.setFixedSize(52, 28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._checked = checked
        self._handle_pos = 26.0 if checked else 4.0
        self._anim = QPropertyAnimation(self, b"handle_pos", self)
        self._anim.setDuration(170)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)

    @pyqtProperty(float)
    def handle_pos(self) -> float:
        return self._handle_pos

    @handle_pos.setter
    def handle_pos(self, value: float) -> None:
        self._handle_pos = value
        self.update()

    def isChecked(self) -> bool:
        return self._checked

    def setCheckedSilently(self, checked: bool) -> None:
        self._checked = checked
        self._anim.stop()
        self._handle_pos = 26.0 if checked else 4.0
        self.update()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self.isEnabled():
            self._checked = not self._checked
            self._animate()
            self.toggled_by_user.emit(self._checked)
        super().mouseReleaseEvent(event)

    def _animate(self) -> None:
        self._anim.stop()
        self._anim.setStartValue(self._handle_pos)
        self._anim.setEndValue(26.0 if self._checked else 4.0)
        self._anim.start()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        if not self.isEnabled():
            track_color = QColor("#21262D")
        elif self._checked:
            track_color = QColor("#2EA043")
        else:
            track_color = QColor("#30363D")

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(track_color)
        painter.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 14, 14)

        thumb_color = QColor("#FFFFFF") if self.isEnabled() else QColor("#8B949E")
        painter.setBrush(thumb_color)
        painter.drawEllipse(QRectF(self._handle_pos, 4, 20, 20))


class MetricCard(QFrame):
    """Tarjeta de indicador visual (RAM, Disco o Estado General)."""

    def __init__(self, emoji: str, title: str, show_bar: bool = True) -> None:
        super().__init__()
        self.setObjectName("MetricCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)

        header = QHBoxLayout()
        header.setSpacing(8)
        self.icon_label = QLabel(emoji)
        self.icon_label.setStyleSheet("font-size: 18px;")
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("color: #9BA6B5; font-size: 12px; font-weight: 600;")
        header.addWidget(self.icon_label)
        header.addWidget(self.title_label)
        header.addStretch()
        layout.addLayout(header)

        self.value_label = QLabel("—")
        self.value_label.setStyleSheet("color: #FFFFFF; font-size: 20px; font-weight: 700;")
        layout.addWidget(self.value_label)

        self.progress: QProgressBar | None = None
        if show_bar:
            self.progress = QProgressBar()
            self.progress.setTextVisible(False)
            self.progress.setRange(0, 100)
            self.progress.setFixedHeight(8)
            layout.addWidget(self.progress)

        self.sub_label = QLabel("")
        self.sub_label.setWordWrap(True)
        self.sub_label.setStyleSheet("color: #8B949E; font-size: 12px;")
        layout.addWidget(self.sub_label)

    def update_metric(self, value_text: str, sub_text: str, percent: float = 0.0, color: str = "#2EA043") -> None:
        self.value_label.setText(value_text)
        self.sub_label.setText(sub_text)
        if self.progress is not None:
            self.progress.setValue(max(0, min(100, int(round(percent)))))
            self.progress.setStyleSheet(
                f"""
                QProgressBar {{
                    background-color: #0D1117;
                    border: 1px solid #262D3A;
                    border-radius: 4px;
                }}
                QProgressBar::chunk {{
                    background-color: {color};
                    border-radius: 3px;
                }}
                """
            )


class ProfileButton(QPushButton):
    """Botón grande de perfil de 1 clic con descripción amigable."""

    def __init__(self, profile: OptimizationProfile, on_click: Callable[[OptimizationProfile], None]) -> None:
        super().__init__()
        self.profile = profile
        self.setObjectName("ProfileBtn")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(96)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(4)

        top = QHBoxLayout()
        top.setSpacing(8)
        emoji_lbl = QLabel(profile.emoji)
        emoji_lbl.setStyleSheet("font-size: 20px; background: transparent;")
        title_lbl = QLabel(profile.title)
        title_lbl.setWordWrap(True)
        title_lbl.setStyleSheet("font-size: 14px; font-weight: 700; color: #FFFFFF; background: transparent;")
        top.addWidget(emoji_lbl)
        top.addWidget(title_lbl, 1)
        layout.addLayout(top)

        sub_lbl = QLabel(profile.subtitle)
        sub_lbl.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {profile.accent_color}; background: transparent;")
        layout.addWidget(sub_lbl)

        desc_lbl = QLabel(profile.description)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet("font-size: 12px; color: #9BA6B5; background: transparent;")
        layout.addWidget(desc_lbl)

        self.clicked.connect(lambda: on_click(self.profile))


class TweakCard(QFrame):
    """Tarjeta de ajuste individual en lenguaje sencillo + detalles técnicos desplegables."""

    def __init__(
        self,
        tweak: TweakItem,
        is_applied: bool,
        on_toggle: Callable[[TweakItem, bool], None],
        on_action: Callable[[TweakItem], None],
    ) -> None:
        super().__init__()
        self.tweak = tweak
        self.setObjectName("TweakCard")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(18, 16, 18, 14)
        outer.setSpacing(10)

        row = QHBoxLayout()
        row.setSpacing(14)

        emoji_lbl = QLabel(tweak.emoji)
        emoji_lbl.setFixedSize(40, 40)
        emoji_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        emoji_lbl.setStyleSheet(
            "font-size: 22px; background-color: #0D1117; border: 1px solid #262D3A; border-radius: 10px;"
        )
        row.addWidget(emoji_lbl, 0, Qt.AlignmentFlag.AlignTop)

        text_col = QVBoxLayout()
        text_col.setSpacing(4)

        title_lbl = QLabel(tweak.title)
        title_lbl.setWordWrap(True)
        title_lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #F0F6FC;")
        text_col.addWidget(title_lbl)

        desc_lbl = QLabel(tweak.plain_description)
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet("font-size: 13px; color: #9BA6B5; line-height: 1.4;")
        text_col.addWidget(desc_lbl)

        meta_text = f"{tweak.category}  ·  {tweak.benefit_summary}"
        if tweak.requires_root:
            meta_text += "  ·  Pide contraseña de administrador"
        else:
            meta_text += "  ·  Sin contraseña"
        meta_lbl = QLabel(meta_text)
        meta_lbl.setWordWrap(True)
        meta_lbl.setStyleSheet("font-size: 12px; color: #7D8590; margin-top: 2px;")
        text_col.addWidget(meta_lbl)

        row.addLayout(text_col, 1)

        self.toggle: ToggleSwitch | None = None
        self.action_btn: QPushButton | None = None

        if tweak.kind == "toggle":
            self.toggle = ToggleSwitch(checked=is_applied)
            self.toggle.toggled_by_user.connect(lambda state: on_toggle(self.tweak, state))
            row.addWidget(self.toggle, 0, Qt.AlignmentFlag.AlignVCenter)
        else:
            self.action_btn = QPushButton("Limpiar ahora")
            self.action_btn.setObjectName("ActionBtn")
            self.action_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.action_btn.clicked.connect(lambda: on_action(self.tweak))
            row.addWidget(self.action_btn, 0, Qt.AlignmentFlag.AlignVCenter)

        outer.addLayout(row)

        # Desplegable opcional "Ver detalles técnicos" oculto por defecto
        self._tech_open = False
        self.tech_btn = QPushButton("▸ Ver detalles técnicos")
        self.tech_btn.setObjectName("TechToggleBtn")
        self.tech_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.tech_btn.clicked.connect(self._toggle_tech_drawer)
        outer.addWidget(self.tech_btn)

        self.tech_drawer = QFrame()
        self.tech_drawer.setObjectName("TechDrawer")
        self.tech_drawer.setVisible(False)
        drawer_layout = QVBoxLayout(self.tech_drawer)
        drawer_layout.setContentsMargins(12, 10, 12, 10)
        drawer_layout.setSpacing(6)

        if tweak.technical_note:
            note_lbl = QLabel(tweak.technical_note)
            note_lbl.setWordWrap(True)
            note_lbl.setStyleSheet("color: #9BA6B5; font-size: 12px;")
            drawer_layout.addWidget(note_lbl)

        cmd_lbl = QLabel(f"$ {tweak.apply_cmd}")
        cmd_lbl.setWordWrap(True)
        cmd_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        cmd_lbl.setStyleSheet(
            "font-family: 'JetBrains Mono', 'DejaVu Sans Mono', monospace; "
            "font-size: 11px; color: #79C0FF;"
        )
        drawer_layout.addWidget(cmd_lbl)
        outer.addWidget(self.tech_drawer)

    def _toggle_tech_drawer(self) -> None:
        self._tech_open = not self._tech_open
        self.tech_drawer.setVisible(self._tech_open)
        self.tech_btn.setText("▾ Ocultar detalles técnicos" if self._tech_open else "▸ Ver detalles técnicos")

    def set_applied(self, applied: bool) -> None:
        if self.toggle is not None:
            self.toggle.setCheckedSilently(applied)

    def set_busy(self, busy: bool) -> None:
        if self.toggle is not None:
            self.toggle.setEnabled(not busy)
        if self.action_btn is not None:
            self.action_btn.setEnabled(not busy)
