import sys
from PySide6.QtWidgets import QApplication
from ui import WallpaperUI
from PySide6.QtGui import QIcon

app = QApplication(sys.argv)

with open("style.qss", "r", encoding="utf-8") as f:
    app.setStyleSheet(f.read())

app.setWindowIcon(QIcon("favicon.ico"))

window = WallpaperUI()
window.show()

sys.exit(app.exec())