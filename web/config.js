// Single place to point both pages at your XYZ raster tile service.
// {z}/{x}/{y} are substituted by Leaflet and by deck.gl's TileLayer.
window.MAP_CONFIG = {
  tileUrlTemplate: "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
  attribution: "&copy; <a href=\"https://www.openstreetmap.org/copyright\" target=\"_blank\">OpenStreetMap</a> contributors",
  center: { lat: 37.7749, lng: -122.4194 },
  zoom: 11
};
