import pandas as pd
import gpxpy
import os

def load_run_data(file_path: str) -> pd.DataFrame:
    """Lädt nur die Basis-Daten (Lat, Lon, Ele, Time) aus CSV oder GPX."""
    extension = os.path.splitext(file_path)[1].lower()

    if extension == '.csv':
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df

    elif extension == '.gpx':
        with open(file_path, 'r', encoding='utf-8') as gpx_file:
            gpx = gpxpy.parse(gpx_file)

        data = []
        for track in gpx.tracks:
            for segment in track.segments:
                for point in segment.points:
                    # extrahieren nur, was wir wirklich brauchen
                    data.append({
                        'latitude': point.latitude,
                        'longitude': point.longitude,
                        'elevation': point.elevation,
                        'timestamp': point.time
                    })

        df = pd.DataFrame(data)
        
        # Zeitstempel vereinheitlichen (Zeitzone entfernen für Berechnungen)
        if not df.empty:
            df['timestamp'] = pd.to_datetime(df['timestamp']).dt.tz_localize(None)
            
        return df
    
    else:
        raise ValueError(f"Dateiformat {extension} wird nicht unterstützt.")