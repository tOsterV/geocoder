import sys
import json
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QLabel, QTextEdit)
from PyQt6.QtWebEngineCore import QWebEngineProfile
from PyQt6.QtWebEngineWidgets import QWebEngineView

from core.parser import clean_address
from core.storage import save_to_cache, check_cache
from core.search import find_coordinates


def run_cli():
    """Консольный режим работы"""
    print('Geocoder Russia (Hybrid Cloud Mode - CLI)')
    print("Введите адрес (или 'exit' для выхода)")
    while True:
        user_input = input('\nAddress: ')
        if user_input.lower() in ['exit', 'выход', 'q']:
            break

        cached_result = check_cache(user_input)
        if cached_result:
            print(f"[МГНОВЕННЫЙ КЭШ] Found: {cached_result['full_address']}")
            print(f"Coordinates: {cached_result['lat']}, {cached_result['lon']}")
            continue

        print("[CLOUD] Ищем во всей России через API...")
        parsed_addr = clean_address(user_input)
        result = find_coordinates(parsed_addr, user_input)

        if result:
            print(f"Found: {result['full_address']}")
            print(f"Coordinates: {result['lat']}, {result['lon']}")
            save_to_cache(user_input, result)
        else:
            print("Error: address not found. Try again.")


class GeocoderApp(QWidget):
    """Графический интерфейс на PyQt6 с картой"""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Geocoder Russia Pro (PyQt6)")
        self.setGeometry(100, 100, 900, 600)
        self.setStyleSheet("background-color: #1e1e1e; color: #ffffff;")

        # Главный контейнер (горизонтальный: слева управление, справа карта)
        main_layout = QHBoxLayout()

        # Левая панель управления
        left_panel = QVBoxLayout()

        self.title_lbl = QLabel("ГЕОКОДЕР РОССИЯ")
        self.title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px; color: #007ACC;")
        left_panel.addWidget(self.title_lbl)

        self.input_lbl = QLabel("Введите адрес в свободной форме:")
        left_panel.addWidget(self.input_lbl)

        self.addr_input = QLineEdit()
        self.addr_input.setPlaceholderText("Пример: екб ленина 26")
        self.addr_input.setStyleSheet("background-color: #2d2d2d; border: 1px solid #444444; padding: 8px; border-radius: 4px; font-size: 13px;")
        self.addr_input.returnPressed.connect(self.start_search)  # Поиск по Enter
        left_panel.addWidget(self.addr_input)

        self.status_lbl = QLabel("Статус: Ожидание ввода...")
        self.status_lbl.setStyleSheet("color: #888888; font-style: italic; margin-top: 5px;")
        left_panel.addWidget(self.status_lbl)

        self.search_btn = QPushButton("Найти адрес")
        self.search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.search_btn.setStyleSheet("""
            QPushButton {
                background-color: #007ACC; font-weight: bold; padding: 10px; border-radius: 4px; margin-top: 10px;
            }
            QPushButton:hover { background-color: #005999; }
        """)
        self.search_btn.clicked.connect(self.start_search)
        left_panel.addWidget(self.search_btn)

        self.result_output = QTextEdit()
        self.result_output.setReadOnly(True)
        self.result_output.setStyleSheet(
            "background-color: #252526; border: 1px solid #444444; border-radius: 4px; margin-top: 15px; font-size: 13px;")
        left_panel.addWidget(self.result_output)

        # Правая панель (Веб-виджет для отображения карты)
        self.map_view = QWebEngineView()
        self.map_view.setStyleSheet("border: 1px solid #444444; border-radius: 4px;")

        # Загружаем дефолтную карту центра России при старте
        self.update_map(60.0, 90.0, zoom=3)

        # Компонуем всё вместе (левая панель занимает 35% ширины, карта - 65%)
        main_layout.addLayout(left_panel, 35)
        main_layout.addWidget(self.map_view, 65)

        self.setLayout(main_layout)

    def update_map(self, lat, lon, zoom=16):
        """Генерирует HTML-страницу с картой OpenStreetMap (Leaflet) и скармливает её виджету"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8" />
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <style>
                html, body, #map {{ width: 100%; height: 100%; margin: 0; padding: 0; }}
            </style>
        </head>
        <body>
            <div id="map"></div>
            <script>
                var map = L.map('map').setView([{lat}, {lon}], {zoom});
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    attribution: '© OpenStreetMap contributors'
                }}).addTo(map);
                L.marker([{lat}, {lon}]).addTo(map);
            </script>
        </body>
        </html>
        """
        self.map_view.setHtml(html)

    def start_search(self):
        user_input = self.addr_input.text().strip()
        if not user_input:
            self.status_lbl.setText("Статус: Введите адрес!")
            self.status_lbl.setStyleSheet("color: #F44336;")
            return

        # 1. Проверяем кэш
        cached_result = check_cache(user_input)
        if cached_result:
            self.status_lbl.setText("Статус: Найдено в кэше! ✨")
            self.status_lbl.setStyleSheet("color: #4CAF50;")

            full_addr = cached_result['full_address']
            lat, lon = cached_result['lat'], cached_result['lon']

            self.result_output.setText(f"<b>Адрес:</b> {full_addr}<br><br><b>Широта:</b> {lat}<br><b>Долгота:</b> {lon}")
            self.update_map(lat, lon)
            return

        # 2. Запрос к API
        self.status_lbl.setText("Статус: Запрос к API Dadata... 🔍")
        self.status_lbl.setStyleSheet("color: #FF9800;")
        QApplication.processEvents()  # Чтобы интерфейс не фризился во время запроса

        parsed_addr = clean_address(user_input)
        result = find_coordinates(parsed_addr, user_input)

        if result:
            self.status_lbl.setText("Статус: Успешно найдено в облаке! ✅")
            self.status_lbl.setStyleSheet("color: #4CAF50;")

            full_addr = result['full_address']
            lat, lon = result['lat'], result['lon']

            self.result_output.setText(f"<b>Эталонный адрес:</b><br>{full_addr}<br><br><b>Широта:</b> {lat}<br><b>Долгота:</b> {lon}")
            self.update_map(lat, lon)

            # Сохраняем в кэш
            save_to_cache(user_input, result)
        else:
            self.status_lbl.setText("Статус: Адрес не найден ❌")
            self.status_lbl.setStyleSheet("color: #F44336;")
            self.result_output.setText("Ничего не нашлось. Проверьте правильность ввода.")


if __name__ == '__main__':
    if '--cli' in sys.argv:
        run_cli()
    else:
        app = QApplication(sys.argv)
        # Отключаем кэш самого браузера PyQt, чтоб не забивал память
        QWebEngineProfile.defaultProfile().setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)

        ex = GeocoderApp()
        ex.show()
        sys.exit(app.exec())