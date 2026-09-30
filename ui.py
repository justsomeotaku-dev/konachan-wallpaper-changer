from PySide6.QtWidgets import (
    QComboBox,
    QLabel,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QWidget,
    QLineEdit,
    QVBoxLayout,
    QScrollArea,
    QHBoxLayout
)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import QTimer, Qt
from wallpaper import WallpaperManager
from winmica import BackdropType, EnableMica, is_mica_supported

ORDERS: list[str] = [
    "id_desc",
    "id",
    "score",
    "score_asc",
    "mpixels",
    "mpixels_asc",
    "landscape",
    "portrait",
    "random",
    "vote"
] # new danbooru system:"rank","rank_1h","rank_3h","rank_6h","rank_12h","rank_24h","rank_4h","favcount","favcount_asc","filesize","filesize_asc",

RATINGS: list[str] = [
    "safe",
    "questionable",
    "explicit"
]
        

class WallpaperUI(QMainWindow):
    IMAGE_WIDTH = 250
    COLUMN_SPACING = 10

    def __init__(self) -> None:
        """Initialize the WallpaperUI."""

        super().__init__()

        # Required for Mica Transparency on Windows
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        if is_mica_supported():
            hwnd = int(self.winId())
            EnableMica(hwnd, BackdropType.MICA)

        self.setWindowOpacity(0.997)

        self.manager = WallpaperManager()
        self.manager.finished.connect(self.on_finished)
        self.manager.images_ready.connect(self.show_images)

        self.resize(800,900)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)


        self.setWindowTitle("Konachan Wallpaper Changer")

        self.tag_input = QLineEdit()
        self.tag_input.setPlaceholderText("Enter Tag")

        self.order_selection = QComboBox()
        self.order_selection.addItems(ORDERS)

        self.rating_selection = QComboBox()
        self.rating_selection.addItems(RATINGS)

        self.limit_spinbox = QSpinBox()
        self.limit_spinbox.setRange(1,100)
        self.limit_spinbox.setValue(20)

        self.button = QPushButton("Load Wallpapers")
        self.button.clicked.connect(self.change)

        self.status = QLabel()

        self.image_scroll = QScrollArea()

        self.container = QWidget()
        self.image_layout = QHBoxLayout(self.container)
        self.image_layout.setContentsMargins(0, 0, 0, 0)
        self.image_layout.setSpacing(self.COLUMN_SPACING)

        self.image_scroll.setWidget(self.container)
        self.image_scroll.setWidgetResizable(True)
    
        layout.addWidget(self.tag_input)
        layout.addWidget(self.order_selection)
        layout.addWidget(self.rating_selection)
        layout.addWidget(self.limit_spinbox)
        layout.addWidget(self.button)
        layout.addWidget(self.status)
        layout.addWidget(self.image_scroll)

        self.columns = []
        self.images = []

        self.update_columns()

        self.resize_timer = QTimer(self)
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.update_columns)

    def change(self) -> None:
        """Fetch wallpapers using the UI settings."""

        tag = self.tag_input.text()
        order = self.order_selection.currentText()
        rating = self.rating_selection.currentText()
        limit = self.limit_spinbox.value()

        self.button.setEnabled(False)

        self.manager.fetch_wallpapers(tag, order, rating, limit)

    def on_finished(self, success: bool, message: str) -> None:
        """Update the status label."""

        self.button.setEnabled(True)
        if success:
            self.status.setStyleSheet("color: green;")
        else:
            self.status.setStyleSheet("color: red;")
        self.status.setText(message)

    def show_images(self, images: list[dict[str, any]]) -> None:
        """Display previews in the UI."""

        self.button.setEnabled(True)

        self.images = images

        self.rebuild_images()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resize_timer.start(120)

    def update_columns(self):
        width = self.image_scroll.viewport().width() 

        column_width = self.IMAGE_WIDTH + self.COLUMN_SPACING
        column_count = max(1, width//(column_width-self.COLUMN_SPACING))

        if column_count == len(self.columns):
            if self.images:
                self.rebuild_images()
            return

        self.create_columns(column_count)

        if self.images:
            self.rebuild_images()

    def create_columns(self, count):
        for col in self.columns:
            while col.count():
                item = col.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()

        while self.image_layout.count():
            item = self.image_layout.takeAt(0)

            if item.layout():
                item.layout().deleteLater()

        self.columns.clear()

        for _ in range(count):
            col = QVBoxLayout()
            col.setContentsMargins(0, 0, 0, 0)
            col.setSpacing(self.COLUMN_SPACING)
            self.image_layout.addLayout(col)
            self.columns.append(col)

    def rebuild_images(self):
        for col in self.columns:
            while col.count():
                item = col.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
    
        total_spacing = self.COLUMN_SPACING * (len(self.columns)-1)
        images_width = (self.image_scroll.viewport().width() - total_spacing) // len(self.columns)
        column_heights = [0] * len(self.columns)

        for image in self.images:
            pixmap = QPixmap()
            pixmap.loadFromData(image["data"])

            label = QLabel()

            scaled = pixmap.scaledToWidth(images_width,Qt.SmoothTransformation)

            label.setPixmap(scaled)  
            label.mousePressEvent = lambda e, img=image: self.select_image(img)

            column = column_heights.index(min(column_heights))
            self.columns[column].addWidget(label)

            column_heights[column] += scaled.height()

        for col in self.columns:
            col.addStretch()


    def select_image(self, image: dict[str, any]) -> None:
        """Set the selected image as the wallpaper."""

        self.manager.set_wallpaper(image["url"])