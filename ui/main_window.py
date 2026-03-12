import sys
from PySide6.QtWidgets import (QMainWindow, QPushButton, QVBoxLayout, 
                             QHBoxLayout, QWidget, QFileDialog, QLabel,
                            QTableWidget, QTableWidgetItem)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import QUrl
from core.data_loader import load_run_data
# Zusammengefasste Imports aus core.calculator
from core.calculator import (calculate_distances, calculate_elevation, 
                            calculate_pace, get_chart_data, calculate_splits)
from map.map_generator import create_map
from ui.charts import ElevationChart

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lauf-Analyse Profi")
        self.resize(1200, 850)

        # 2. Layouts definieren
        main_layout = QHBoxLayout()
        sidebar = QVBoxLayout()
        right_content = QVBoxLayout() # Der vertikale Stapel für Karte & Chart

        # 1. Widgets konfigurieren
        self.btn_open = QPushButton("Lauf-Daten einladen")
        self.btn_open.setFixedHeight(40)
        
        self.btn_open.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
        """)
        
        self.lbl_stats = QLabel("Bitte eine Datei laden...")
        self.lbl_stats.setWordWrap(True)
        self.lbl_stats.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                background-color: #ecf0f1;
                font-size: 15px;
                padding: 15px;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
            }
        """)

        # Diagramm-Objekt
        self.chart = ElevationChart() 
        self.chart.setFixedHeight(300) # Feste Höhe für das Diagramm unten

        # Die Splits-Tabelle
        self.table_splits = QTableWidget()
        self.table_splits.setColumnCount(2)
        self.table_splits.setHorizontalHeaderLabels(["Kilometer", "Pace"])
        self.table_splits.verticalHeader().setVisible(False)
        self.table_splits.setStyleSheet("background-color: white; color: black;")
        
        # Browser / Karte
        self.browser = QWebEngineView()
        self.browser.settings().setAttribute(self.browser.settings().WebAttribute.LocalContentCanAccessRemoteUrls, True)
        self.browser.settings().setAttribute(self.browser.settings().WebAttribute.JavascriptEnabled, True)
        
        # --- ZUSAMMENBAU ---

        # Sidebar (Links)
        sidebar.addWidget(self.btn_open)
        sidebar.addWidget(self.lbl_stats)
        sidebar.addWidget(QLabel("<b>Kilometer-Splits:</b>"))
        sidebar.addWidget(self.table_splits)
        sidebar.addStretch()
        
        # Rechte Seite (Karte oben, Chart unten)
        right_content.addWidget(self.browser, 2) # Karte nimmt 2 Teile Platz
        right_content.addWidget(self.chart, 1)   # Chart nimmt 1 Teil Platz

        # Haupt-Layout verbinden
        main_layout.addLayout(sidebar, 1)        # Sidebar nimmt ca. 25% Breite
        main_layout.addLayout(right_content, 3) # Rechts nimmt ca. 75% Breite

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        self.btn_open.clicked.connect(self.open_file)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Datei wählen", "", "Lauf-Dateien (*.csv *.gpx)")
        
        if file_path:
            try:
                df = load_run_data(file_path)
                df = calculate_distances(df)
                
                km = df['total_dist_km'].max()
                ascent = calculate_elevation(df)
                pace = calculate_pace(km, df['timestamp'].iloc[0], df['timestamp'].iloc[-1])
                
                # HTML für die Statistik-Anzeige
                stats_html = (
                    f"<div style='color: #2c3e50;'>"
                    f"<h2>Statistiken</h2>"
                    f"<hr>"
                    f"<p><b>Distanz:</b> {km:.2f} km</p>"
                    f"<p><b>Aufstieg:</b> {ascent:.1f} m</p>"
                    f"<p><b>Ø Pace:</b> {pace:.2f} min/km</p>"
                    f"</div>"
                )
                self.lbl_stats.setText(stats_html)
                
                # Karte generieren
                map_path = create_map(df)
                self.browser.setUrl(QUrl.fromLocalFile(map_path))

                # 4. Chart aktualisieren
                dist_list, ele_list = get_chart_data(df)
                self.chart.update_chart(dist_list, ele_list)

                # 5. Splits berechnen und Tabelle füllen
                splits = calculate_splits(df)
                
                self.table_splits.setRowCount(len(splits))
                for row, split in enumerate(splits):
                    self.table_splits.setItem(row, 0, QTableWidgetItem(str(split["Kilometer"])))
                    self.table_splits.setItem(row, 1, QTableWidgetItem(split["Pace"]))
                
            except Exception as e:
                self.lbl_stats.setText(f"<b style='color:red;'>Fehler:</b><br>{str(e)}")