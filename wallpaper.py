import win32gui
import win32con
from pathlib import Path
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtCore import QJsonDocument, QObject, QUrlQuery, Signal, QUrl
import time

class WallpaperManager(QObject):
    images_ready = Signal(list)
    finished = Signal(bool, str)

    def __init__(self) -> None:
        """Initialize the WallpaperManager."""

        super().__init__()

        self.network = QNetworkAccessManager(self)
        self.folder = Path.home() / "Pictures" / "KonachanWallpapers"
        self.folder.mkdir(parents=True, exist_ok=True)

    def fetch_wallpapers(self, tag: str, order: str, rating: str, limit: int) -> None:
        """Fetch wallpaper from Konachan and download previews."""

        self.start = time.perf_counter()
        url = QUrl("https://konachan.com/post.json")
        query = QUrlQuery()
        query.addQueryItem("limit", str(limit))
        query.addQueryItem("tags", f"{tag} -animated order:{order} rating:{rating}")
        url.setQuery(query)

        reply = self.network.get(QNetworkRequest(url))
        reply.finished.connect(lambda r=reply: self._image_info(r))

    def _image_info(self, reply: QNetworkReply) -> None: 
        """Process the API response."""

        if reply.error() != QNetworkReply.NetworkError.NoError:
            self.finished.emit(False, "Network error") 
            reply.deleteLater()
            return

        raw = reply.readAll()
        doc = QJsonDocument.fromJson(raw)

        if doc.isNull():
            self.finished.emit(False, "JSON parse error")
            reply.deleteLater()
            return

        posts = doc.toVariant()

        if not posts:
            self.finished.emit(False, "No images found")
            reply.deleteLater()
            return

        self.pending_images = []

        valid_posts = [
            post for post in posts
            if post.get("preview_url")
        ]

        if not valid_posts:
            self.finished.emit(False, "No valid images found")
            reply.deleteLater()
            return

        self.pending_count = len(valid_posts)

        for post in valid_posts:
            url = post.get("preview_url")

            if not url:
                continue

            request = QNetworkRequest(QUrl(url)) 
            request.setRawHeader(b"User-Agent",b"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36") 
            request.setRawHeader(b"Referer",b"https://konachan.com/")

            download_reply = self.network.get(request)
            download_reply.finished.connect(lambda r=download_reply, p=post: self._download_finished(r,p))

        reply.deleteLater()

    def _download_finished(self, reply: QNetworkReply, post: dict[str, any]) -> None:
        """Stores downloaded image data."""

        if reply.error() == QNetworkReply.NetworkError.NoError:
            self.pending_images.append({
                "url": post.get("file_url"),
                "data": bytes(reply.readAll())
            })

        self.pending_count  -= 1

        if self.pending_count == 0:
            if self.pending_images:
                self.images_ready.emit(self.pending_images)
                time_elapsed = time.perf_counter() - self.start
                self.finished.emit(True, f"Images fetched ({time_elapsed:.2f}s)")
            else:
                self.finished.emit(False, "No images downloaded")

        reply.deleteLater()

    def set_wallpaper(self, url: str) -> None:
        """"Download an image from url."""

        self.start = time.perf_counter()
        request = QNetworkRequest(QUrl(url))
        request.setRawHeader(b"User-Agent",b"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36") 
        request.setRawHeader(b"Referer",b"https://konachan.com/")
        reply = self.network.get(request)
        reply.finished.connect(lambda r=reply: self._save_wallpaper(r))


    def _save_wallpaper(self, reply: QNetworkReply) -> None:
        """Set the downloaded image as wallpaper."""

        if reply.error() != QNetworkReply.NetworkError.NoError:
            self.finished.emit(False, "Download failed")
            reply.deleteLater()
            return

        filename = self.folder / "konachan.jpg"

        with open(filename, "wb") as f:
            f.write(bytes(reply.readAll()))

        try:
            win32gui.SystemParametersInfo(
                win32con.SPI_SETDESKWALLPAPER,
                str(filename.absolute()),
                win32con.SPIF_UPDATEINIFILE | win32con.SPIF_SENDCHANGE
            )
        except Exception as e:
            self.finished.emit(False, str(e))
            return

        time_elapsed = time.perf_counter() - self.start
        self.finished.emit(True, f"Wallpaper changed ({time_elapsed:.2f}s)")
        reply.deleteLater()