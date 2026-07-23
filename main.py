import os
import random
import sys
from pathlib import Path

# Must be set before QApplication exists, and before QtWebEngine spins up
# Chromium: without this, the embedded Chromium frequently GPU-blocklists
# WebGL on Linux and deck.gl's canvas renders as flat grey with no JS error.
os.environ.setdefault(
    "QTWEBENGINE_CHROMIUM_FLAGS",
    "--enable-webgl --ignore-gpu-blocklist --enable-gpu-rasterization",
)

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWebChannel import QWebChannel
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QToolBar

from bridge import Bridge

WEB_DIR = Path(__file__).parent / "web"

SF_CENTER = (37.7749, -122.4194)

# Identifies this app to your tile server (useful for its access logs / rate
# limiting). Edit freely — no longer tied to any third-party CDN policy now
# that Leaflet/deck.gl are vendored locally and tiles come from your own service.
APP_USER_AGENT = "QtWebEngineMapDemo/1.0 (contact: kf5kfj@gmail.com)"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt6 WebEngine + Leaflet / deck.gl (QWebChannel)")
        self.resize(1100, 800)

        QWebEngineProfile.defaultProfile().setHttpUserAgent(APP_USER_AGENT)

        self.bridge = Bridge()
        self.channel = QWebChannel()
        self.channel.registerObject("bridge", self.bridge)
        self.point_ids: list[str] = []
        self._next_id = 0

        self.leaflet_view = self._make_view(WEB_DIR / "leaflet.html")
        self.deck_view = self._make_view(WEB_DIR / "deck.html")

        self.stack = QStackedWidget()
        self.stack.addWidget(self.leaflet_view)
        self.stack.addWidget(self.deck_view)
        self.setCentralWidget(self.stack)

        self._build_toolbar()

    def _make_view(self, html_path: Path) -> QWebEngineView:
        view = QWebEngineView()
        # Pages are loaded from file://; Leaflet/deck.gl are vendored locally
        # (same origin), but tile images still come from a remote tile
        # service, which QtWebEngine blocks from file:// unless allowed here.
        view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True
        )
        view.settings().setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
        view.settings().setAttribute(
            QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, True
        )
        view.page().setWebChannel(self.channel)
        view.load(QUrl.fromLocalFile(str(html_path)))
        return view

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Main")
        self.addToolBar(toolbar)

        toolbar.addAction("Leaflet", lambda: self.stack.setCurrentWidget(self.leaflet_view))
        toolbar.addAction("deck.gl", lambda: self.stack.setCurrentWidget(self.deck_view))
        toolbar.addSeparator()
        toolbar.addAction("Add random point", self.add_random_point)
        toolbar.addAction("Clear points", self.clear_points)

    def add_random_point(self) -> None:
        lat = SF_CENTER[0] + random.uniform(-0.05, 0.05)
        lng = SF_CENTER[1] + random.uniform(-0.05, 0.05)
        point_id = f"pt-{self._next_id}"
        self._next_id += 1
        self.point_ids.append(point_id)
        self.bridge.pointAdded.emit(point_id, lat, lng, point_id)

    def clear_points(self) -> None:
        for point_id in self.point_ids:
            self.bridge.pointRemoved.emit(point_id)
        self.point_ids.clear()


def main() -> None:
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseDesktopOpenGL, True)
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
