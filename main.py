"""Punto de entrada principal de Deb11 Optimizer."""

import os
from pathlib import Path
import sys

from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication

from deb11_optimizer import APP_NAME
from deb11_optimizer.ui.main_window import MainWindow


def _find_icon_path() -> str:
    candidates = [
        Path(__file__).resolve().parent / "assets" / "deb11-optimizer.png",
        Path("/usr/share/icons/hicolor/256x256/apps/deb11-optimizer.png"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return ""


def main() -> int:
    # Mejora compatibilidad gráfica en Wayland/X11 dentro de AppImage
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setDesktopFileName("deb11-optimizer")

    icon_path = _find_icon_path()
    if icon_path:
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
