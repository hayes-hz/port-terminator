"""QSS 样式表 - 紫色主题"""
STYLES = """
* {
    font-family: "Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 15px;
    color: #2D2A4A;
}

QMainWindow {
    background: #FFFFFF;
}

#titleLabel {
    font-size: 32px;
    font-weight: 700;
    color: #2D2A4A;
}

#subtitleLabel {
    font-size: 16px;
    color: #8B89A8;
}

#iconLabel {
    font-size: 40px;
    color: #7C3AED;
    qproperty-alignment: AlignCenter;
}

#inputField {
    background: #F4F3FB;
    border: 2px solid #E5E2F5;
    border-radius: 12px;
    padding: 13px 18px;
    font-size: 20px;
    color: #2D2A4A;
    selection-background-color: #7C3AED;
}

#inputField:focus {
    border: 2px solid #7C3AED;
    background: #FFFFFF;
}

#queryBtn {
    background: #5B5BFF;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px 26px;
    min-width: 116px;
    font-size: 17px;
    font-weight: 600;
}

#queryBtn:hover { background: #4747E0; }
#queryBtn:pressed { background: #3636B8; }
#queryBtn:disabled { background: #C5C5E0; color: #FFFFFF; }

#killBtn {
    background: #FF5A5A;
    color: white;
    border: none;
    border-radius: 12px;
    padding: 12px 26px;
    min-width: 136px;
    font-size: 17px;
    font-weight: 600;
}

#killBtn:hover { background: #E04545; }
#killBtn:pressed { background: #B83838; }
#killBtn:disabled { background: #F5C0C0; color: #FFFFFF; }

#resultCard {
    background: #F9F8FE;
    border: 1px solid #E5E2F5;
    border-radius: 16px;
}

#resultTitle {
    font-size: 20px;
    font-weight: 600;
    color: #2D2A4A;
}

#resultEmpty {
    color: #2EAD6B;
    font-size: 22px;
    font-weight: 600;
    qproperty-alignment: AlignCenter;
}

#resultError {
    color: #FF5A5A;
    font-size: 18px;
    qproperty-alignment: AlignCenter;
}

#processList {
    background: transparent;
    border: none;
    outline: none;
    font-size: 16px;
}

#statusBar {
    background: #F4F3FB;
    color: #5A5775;
    font-size: 14px;
    padding: 8px 12px;
    border-top: 1px solid #E5E2F5;
}

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 4px 2px;
}

QScrollBar::handle:vertical {
    background: #C9C5E0;
    border-radius: 5px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover { background: #A09BC8; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
"""
