"""Ventana principal de Deb11 Optimizer."""

from typing import Dict, List

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from deb11_optimizer import APP_NAME, APP_SUBTITLE, APP_VERSION
from deb11_optimizer.backup_manager import (
    build_restore_commands,
    capture_initial_state,
    clear_backup,
    get_backup_timestamp,
    has_backup,
)
from deb11_optimizer.runner import CommandStep, TaskRunnerThread
from deb11_optimizer.system_info import collect_metrics, detect_all_tweak_states
from deb11_optimizer.tweaks import PROFILES, TWEAKS, OptimizationProfile, TweakItem, get_tweak
from deb11_optimizer.ui.styles import DARK_STYLESHEET
from deb11_optimizer.ui.widgets import MetricCard, ProfileButton, TweakCard


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — Debian 11")
        self.resize(1040, 760)
        self.setMinimumSize(860, 620)
        self.setStyleSheet(DARK_STYLESHEET)

        self._runner: TaskRunnerThread | None = None
        self._active_category = "Todos"
        self._tweak_cards: Dict[str, TweakCard] = {}
        self._profile_buttons: List[ProfileButton] = []
        self._filter_buttons: Dict[str, QPushButton] = {}

        root = QWidget()
        root.setObjectName("RootCanvas")
        self.setCentralWidget(root)

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(24, 20, 24, 20)
        root_layout.setSpacing(16)

        # Cabecera limpia
        header = QHBoxLayout()
        header_text = QVBoxLayout()
        header_text.setSpacing(2)
        title_lbl = QLabel(f"🐧 {APP_NAME}")
        title_lbl.setStyleSheet("font-size: 22px; font-weight: 800; color: #FFFFFF;")
        sub_lbl = QLabel(f"{APP_SUBTITLE}  ·  v{APP_VERSION}")
        sub_lbl.setStyleSheet("font-size: 13px; color: #8B949E;")
        header_text.addWidget(title_lbl)
        header_text.addWidget(sub_lbl)
        header.addLayout(header_text, 1)

        self.backup_lbl = QLabel("")
        self.backup_lbl.setStyleSheet("font-size: 12px; color: #8B949E;")
        header.addWidget(self.backup_lbl)

        self.refresh_btn = QPushButton("↻ Analizar ahora")
        self.refresh_btn.setObjectName("RefreshBtn")
        self.refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh_dashboard)
        header.addWidget(self.refresh_btn)

        root_layout.addLayout(header)

        # Dashboard de 3 medidores
        metrics_row = QHBoxLayout()
        metrics_row.setSpacing(14)
        self.ram_card = MetricCard("🧠", "Memoria RAM usada", show_bar=True)
        self.disk_card = MetricCard("💾", "Espacio en disco", show_bar=True)
        self.status_card = MetricCard("🩺", "Estado general del sistema", show_bar=False)
        metrics_row.addWidget(self.ram_card, 1)
        metrics_row.addWidget(self.disk_card, 1)
        metrics_row.addWidget(self.status_card, 1)
        root_layout.addLayout(metrics_row)

        # Barra de progreso en segundo plano (oculta cuando no hay tarea activa)
        self.progress_banner = QFrame()
        self.progress_banner.setObjectName("ProgressBanner")
        self.progress_banner.setVisible(False)
        prog_layout = QVBoxLayout(self.progress_banner)
        prog_layout.setContentsMargins(16, 12, 16, 12)
        prog_layout.setSpacing(8)
        self.progress_label = QLabel("Preparando...")
        self.progress_label.setStyleSheet("font-size: 13px; font-weight: 600; color: #E6EDF3;")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setTextVisible(False)
        prog_layout.addWidget(self.progress_label)
        prog_layout.addWidget(self.progress_bar)
        root_layout.addWidget(self.progress_banner)

        # Área desplazable con perfiles + tarjetas de ajustes
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 4, 8, 12)
        scroll_layout.setSpacing(18)

        # Sección: Perfiles rápidos de 1 clic
        profiles_title = QLabel("Perfiles rápidos de 1 clic")
        profiles_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #FFFFFF;")
        scroll_layout.addWidget(profiles_title)

        profiles_grid = QGridLayout()
        profiles_grid.setSpacing(12)
        for idx, profile in enumerate(PROFILES):
            btn = ProfileButton(profile, self._on_profile_clicked)
            self._profile_buttons.append(btn)
            profiles_grid.addWidget(btn, idx // 2, idx % 2)
        scroll_layout.addLayout(profiles_grid)

        # Sección: Ajustes individuales + filtros
        tweaks_header = QHBoxLayout()
        tweaks_title = QLabel("Ajustes individuales (explicados en lenguaje sencillo)")
        tweaks_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #FFFFFF;")
        tweaks_header.addWidget(tweaks_title, 1)

        for cat in ("Todos", "Rendimiento", "Servicios", "Limpieza"):
            fbtn = QPushButton(cat)
            fbtn.setObjectName("FilterBtn")
            fbtn.setProperty("active", "true" if cat == "Todos" else "false")
            fbtn.setCursor(Qt.CursorShape.PointingHandCursor)
            fbtn.clicked.connect(lambda _, c=cat: self._set_category_filter(c))
            self._filter_buttons[cat] = fbtn
            tweaks_header.addWidget(fbtn)
        scroll_layout.addLayout(tweaks_header)

        self.tweaks_container = QVBoxLayout()
        self.tweaks_container.setSpacing(10)

        initial_states = detect_all_tweak_states()
        for tweak in TWEAKS:
            card = TweakCard(
                tweak=tweak,
                is_applied=initial_states.get(tweak.id, False),
                on_toggle=self._on_tweak_toggled,
                on_action=self._on_tweak_action,
            )
            self._tweak_cards[tweak.id] = card
            self.tweaks_container.addWidget(card)

        scroll_layout.addLayout(self.tweaks_container)
        scroll_layout.addStretch()
        scroll.setWidget(scroll_content)
        root_layout.addWidget(scroll, 1)

        # Refresco inicial y periódico ligero (cada 6 segundos)
        self.refresh_dashboard()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_metrics_only)
        self._timer.start(6000)

    def _refresh_metrics_only(self) -> None:
        m = collect_metrics()

        ram_color = "#2EA043" if m.ram_percent < 70 else ("#D29922" if m.ram_percent < 85 else "#F85149")
        self.ram_card.update_metric(
            f"{m.ram_used_gb:.1f} / {m.ram_total_gb:.1f} GB ({m.ram_percent:.0f}%)",
            f"Quedan {m.ram_free_gb:.1f} GB libres · {m.cpu_cores} núcleos",
            percent=m.ram_percent,
            color=ram_color,
        )

        disk_color = "#388BFD" if m.disk_percent < 80 else ("#D29922" if m.disk_percent < 90 else "#F85149")
        self.disk_card.update_metric(
            f"{m.disk_free_gb:.1f} GB libres",
            f"Usados {m.disk_used_gb:.1f} de {m.disk_total_gb:.1f} GB · {m.cleanable_mb:.0f} MB limpiables",
            percent=m.disk_percent,
            color=disk_color,
        )

        status_colors = {"good": "#2EA043", "warning": "#D29922", "critical": "#F85149"}
        scolor = status_colors.get(m.status_level, "#2EA043")
        self.status_card.value_label.setStyleSheet(f"color: {scolor}; font-size: 20px; font-weight: 700;")
        self.status_card.update_metric(m.status_label, f"{m.status_hint}\n{m.os_name}")

        if has_backup():
            ts = get_backup_timestamp() or "activa"
            self.backup_lbl.setText(f"🛡️ Copia de seguridad: {ts}")
        else:
            self.backup_lbl.setText("🛡️ Copia de seguridad automática lista")

    def refresh_dashboard(self) -> None:
        self._refresh_metrics_only()
        states = detect_all_tweak_states()
        for tid, card in self._tweak_cards.items():
            card.set_applied(states.get(tid, False))

    def _set_category_filter(self, category: str) -> None:
        self._active_category = category
        for cat, btn in self._filter_buttons.items():
            btn.setProperty("active", "true" if cat == category else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        for tweak in TWEAKS:
            card = self._tweak_cards[tweak.id]
            card.setVisible(category == "Todos" or tweak.category == category)

    def _set_busy_state(self, busy: bool) -> None:
        self.refresh_btn.setEnabled(not busy)
        for btn in self._profile_buttons:
            btn.setEnabled(not busy)
        for card in self._tweak_cards.values():
            card.set_busy(busy)
        self.progress_banner.setVisible(busy)

    def _start_steps(self, steps: List[CommandStep], clear_backup_on_success: bool = False) -> None:
        if self._runner is not None and self._runner.isRunning():
            return
        self._set_busy_state(True)
        self.progress_bar.setValue(5)
        self.progress_label.setText("Iniciando tarea en segundo plano...")

        self._runner = TaskRunnerThread(steps, clear_backup_on_success=clear_backup_on_success)
        self._runner.progress_changed.connect(self._on_progress)
        self._runner.finished_result.connect(self._on_finished)
        self._runner.start()

    def _on_progress(self, pct: int, message: str) -> None:
        self.progress_bar.setValue(pct)
        self.progress_label.setText(message)

    def _on_finished(self, ok: bool, message: str) -> None:
        clear_bk = bool(self._runner and self._runner.clear_backup_on_success)
        self._set_busy_state(False)
        if ok and clear_bk:
            clear_backup()
        self.refresh_dashboard()

        if ok:
            QMessageBox.information(self, "Deb11 Optimizer", f"✅ {message}")
        else:
            QMessageBox.warning(self, "Deb11 Optimizer", f"⚠️ {message}")

    def _on_tweak_toggled(self, tweak: TweakItem, enable: bool) -> None:
        if enable:
            capture_initial_state([tweak.id])
            steps = [CommandStep(label=f"Activando: {tweak.title}", command=tweak.apply_cmd, requires_root=tweak.requires_root)]
        else:
            if not tweak.revert_cmd:
                self.refresh_dashboard()
                return
            steps = [CommandStep(label=f"Revirtiendo: {tweak.title}", command=tweak.revert_cmd, requires_root=tweak.requires_root)]
        self._start_steps(steps)

    def _on_tweak_action(self, tweak: TweakItem) -> None:
        steps = [CommandStep(label=tweak.title, command=tweak.apply_cmd, requires_root=tweak.requires_root)]
        self._start_steps(steps)

    def _on_profile_clicked(self, profile: OptimizationProfile) -> None:
        if profile.is_restore:
            if not has_backup():
                QMessageBox.information(
                    self,
                    "Sin copia de seguridad",
                    "Todavía no hay cambios registrados para restaurar. Tu sistema sigue en su estado original.",
                )
                return

            reply = QMessageBox.question(
                self,
                "Restaurar Todo",
                "¿Quieres devolver Debian 11 exactamente a como estaba antes de usar Deb11 Optimizer?\n\n"
                "Se restaurarán los parámetros de memoria y servicios desde tu copia de seguridad automática.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return

            cmds, found = build_restore_commands()
            if not found or not cmds:
                QMessageBox.information(self, "Restaurar Todo", "No se encontraron ajustes pendientes de restaurar.")
                return

            steps = [
                CommandStep(label=f"Restaurando ajuste {i + 1} de {len(cmds)}...", command=cmd, requires_root=True)
                for i, cmd in enumerate(cmds)
            ]
            self._start_steps(steps, clear_backup_on_success=True)
            return

        # Perfil normal
        tweaks_to_apply: List[TweakItem] = []
        for tid in profile.tweak_ids:
            t = get_tweak(tid)
            if t is not None:
                tweaks_to_apply.append(t)

        summary_lines = "\n".join(f"• {t.emoji} {t.title}" for t in tweaks_to_apply)
        reply = QMessageBox.question(
            self,
            profile.title,
            f"{profile.description}\n\nSe aplicarán estas mejoras:\n{summary_lines}\n\n"
            "Se guardará una copia de seguridad automática antes de aplicar cambios.\n¿Continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        toggle_ids = [t.id for t in tweaks_to_apply if t.kind == "toggle"]
        if toggle_ids:
            capture_initial_state(toggle_ids)

        steps = [
            CommandStep(label=f"{t.emoji} {t.title}", command=t.apply_cmd, requires_root=t.requires_root)
            for t in tweaks_to_apply
        ]
        self._start_steps(steps)
