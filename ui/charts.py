from PySide6.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class ElevationChart(QWidget):
    def __init__(self):
        super().__init__()
        # 1. Die "Leinwand" für das Diagramm erstellen
        self.fig = Figure(figsize=(5, 3), dpi=100)
        self.canvas = FigureCanvas(self.fig)
        self.ax = self.fig.add_subplot(111) # Ein einziges Diagramm
        
        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def update_chart(self, distances, elevations):
        """Zeichnet das Diagramm mit neuen Daten."""
        self.ax.clear()
        
        # Schickes Design: Blaue Linie mit Füllung
        self.ax.plot(distances, elevations, color='#3498db', linewidth=2)
        self.ax.fill_between(distances, elevations, color='#3498db', alpha=0.3)
        
        # Beschriftungen
        self.ax.set_title("Höhenprofil", fontsize=10, fontweight='bold')
        self.ax.set_xlabel("Distanz (km)", fontsize=8)
        self.ax.set_ylabel("Höhe (m)", fontsize=8)
        self.ax.grid(True, linestyle='--', alpha=0.6)
        
        self.fig.tight_layout()
        self.canvas.draw()