import sys
from PySide6.QtWidgets import QApplication
from ui.main_window import MainWindow

if __name__ == "__main__":
    # 1. Die App-Instanz erstellen
    app = QApplication(sys.argv)
    
    # 2. Das Fenster erstellen
    window = MainWindow()
    window.show()
    
    # 3. Den "Event-Loop" starten (hält das Fenster offen)
    sys.exit(app.exec())