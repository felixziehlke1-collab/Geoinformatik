import folium
import pandas as pd
from pathlib import Path

def create_map(df: pd.DataFrame, output_file: str = "track_map.html") -> str:
    """Erstellt eine HTML-Karte und gibt den absoluten Pfad zurück."""
    
    start_lat = df['latitude'].iloc[0]
    start_lon = df['longitude'].iloc[0]
    
    # Karte erstellen
    m = folium.Map(
        location=[start_lat, start_lon], 
        zoom_start=15,
        tiles="OpenStreetMap" # Sicherstellen, dass Standard-Tiles genutzt werden
    )
    
    # Track zeichnen
    points = df[['latitude', 'longitude']].values.tolist()
    folium.PolyLine(points, color="red", weight=5, opacity=0.8).add_to(m)
    
    # Start/Ziel
    folium.Marker(points[0], popup="Start").add_to(m)
    folium.Marker(points[-1], popup="Ziel").add_to(m)
    
    m.fit_bounds(m.get_bounds())

    # --- DER FIX ---
    # JS-Ressourcen über HTTPS laden soll
    # und nicht relativ zum Dateipfad
    m.default_js = [
        ('leaflet', 'https://cdn.jsdelivr.net/npm/leaflet@1.9.3/dist/leaflet.js'),
        ('jquery', 'https://code.jquery.com/jquery-3.7.1.min.js'),
        ('bootstrap', 'https://cdn.jsdelivr.net/npm/bootstrap@5.2.2/dist/js/bootstrap.bundle.min.js'),
        ('awesome_markers', 'https://cdnjs.cloudflare.com/ajax/libs/Leaflet.awesome-markers/2.0.2/leaflet.awesome-markers.js')
    ]

    path_obj = Path(output_file).resolve()
    m.save(str(path_obj))
    
    return str(path_obj)