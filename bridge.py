from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot


class Bridge(QObject):
    """QWebChannel-exposed bridge shared by every web page.

    Python -> JS: emit pointAdded/pointRemoved, pages listen and update
    their own layer (Leaflet marker, deck.gl ScatterplotLayer point).

    JS -> Python: pages call bridge.mapClicked(source, lat, lng) as a
    slot invocation over the same channel.
    """

    pointAdded = pyqtSignal(str, float, float, str)
    pointRemoved = pyqtSignal(str)

    @pyqtSlot(str, float, float)
    def mapClicked(self, source: str, lat: float, lng: float) -> None:
        print(f"[{source}] clicked at {lat:.5f}, {lng:.5f}")
