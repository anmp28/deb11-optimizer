"""Tema oscuro moderno para Deb11 Optimizer en PyQt6."""

DARK_STYLESHEET = """
QMainWindow, QWidget#RootCanvas {
    background-color: #0D1117;
    color: #E6EDF3;
    font-family: "Cantarell", "Noto Sans", "Segoe UI", sans-serif;
    font-size: 13px;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    background: #0D1117;
    width: 10px;
    margin: 2px;
}

QScrollBar::handle:vertical {
    background: #2B3340;
    border-radius: 5px;
    min-height: 28px;
}

QScrollBar::handle:vertical:hover {
    background: #3D4758;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QFrame#CardSurface, QFrame#MetricCard, QFrame#TweakCard, QFrame#ProgressBanner {
    background-color: #161B22;
    border: 1px solid #262D3A;
    border-radius: 12px;
}

QFrame#TweakCard:hover {
    border: 1px solid #384355;
    background-color: #1A2029;
}

QPushButton#ProfileBtn {
    background-color: #161B22;
    border: 1px solid #2A3240;
    border-radius: 12px;
    text-align: left;
    padding: 14px 16px;
    color: #E6EDF3;
}

QPushButton#ProfileBtn:hover {
    background-color: #1C232D;
    border: 1px solid #485468;
}

QPushButton#ProfileBtn:disabled {
    opacity: 0.55;
    color: #7D8590;
}

QPushButton#FilterBtn {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    padding: 7px 14px;
    color: #9BA6B5;
    font-weight: 600;
}

QPushButton#FilterBtn:hover {
    color: #E6EDF3;
    background-color: #1C232D;
}

QPushButton#FilterBtn[active="true"] {
    background-color: #212833;
    border: 1px solid #343F50;
    color: #FFFFFF;
}

QPushButton#ActionBtn {
    background-color: #238636;
    border: none;
    border-radius: 8px;
    padding: 8px 16px;
    color: #FFFFFF;
    font-weight: 600;
}

QPushButton#ActionBtn:hover {
    background-color: #2EA043;
}

QPushButton#ActionBtn:disabled {
    background-color: #1F3A26;
    color: #8B949E;
}

QPushButton#RefreshBtn {
    background-color: #21262D;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 7px 14px;
    color: #E6EDF3;
    font-weight: 600;
}

QPushButton#RefreshBtn:hover {
    background-color: #2B313A;
}

QPushButton#TechToggleBtn {
    background-color: transparent;
    border: none;
    color: #7D8590;
    font-size: 12px;
    text-align: left;
    padding: 2px 0px;
}

QPushButton#TechToggleBtn:hover {
    color: #C9D1D9;
}

QFrame#TechDrawer {
    background-color: #0B0F14;
    border: 1px solid #222934;
    border-radius: 8px;
}

QProgressBar {
    background-color: #0D1117;
    border: 1px solid #262D3A;
    border-radius: 6px;
    height: 10px;
    text-align: center;
}

QProgressBar::chunk {
    background-color: #2EA043;
    border-radius: 5px;
}
"""
