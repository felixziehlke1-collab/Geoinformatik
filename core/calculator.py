import pandas as pd
from pyproj import Geod

def calculate_distances(df: pd.DataFrame) -> pd.DataFrame:
    """Berechnet die Distanz zwischen aufeinanderfolgenden Punkten."""
    geoid = Geod(ellps='WGS84')
    
    # Koordinaten verschieben für Punkt-zu-Punkt Vergleich
    df['lat_next'] = df['latitude'].shift(-1)
    df['lon_next'] = df['longitude'].shift(-1)
    
    def get_step_distance(row):
        if pd.isna(row['lat_next']):
            return 0.0
        _, _, distance = geoid.inv(row['longitude'], row['latitude'], 
                                   row['lon_next'], row['lat_next'])
        return distance

    df['dist_meters'] = df.apply(get_step_distance, axis=1)
    df['total_dist_km'] = df['dist_meters'].cumsum() / 1000
    return df

# --- Ergänzungen ---

def calculate_elevation(df: pd.DataFrame, threshold: float = 0.5) -> float:
    """Berechnet den kumulierten Aufstieg mit einem Schwellenwert-Filter."""
    # Unterschied zur vorherigen Zeile berechnen
    df['ele_diff'] = df['elevation'].diff().fillna(0)
    
    # Nur positive Unterschiede (Aufstieg) über dem Schwellenwert addieren
    ascent = df[df['ele_diff'] > threshold]['ele_diff'].sum()
    return float(ascent)

def calculate_pace(total_dist_km: float, start_time: pd.Timestamp, end_time: pd.Timestamp) -> float:
    """Berechnet das Tempo (Pace) in Minuten pro Kilometer."""
    if total_dist_km <= 0:
        return 0.0
    
    # Dauer in Minuten berechnen
    duration_min = (end_time - start_time).total_seconds() / 60
    
    # Pace = Minuten / Kilometer
    return duration_min / total_dist_km

def get_chart_data(df: pd.DataFrame):
    """Gibt Distanz und Höhe als Listen für das Diagramm zurück."""
    # Kumulierte Distanz (X-Achse) und die Höhe (Y-Achse)
    return df['total_dist_km'].tolist(), df['elevation'].tolist()

def calculate_splits(df: pd.DataFrame):
    """Berechnet die Pace für jeden einzelnen Kilometer."""
    splits = []
    # Runden der Gesamtdistanz, um zu wissen, wie viele volle km wir haben
    total_km = int(df['total_dist_km'].max())
    
    last_time = df['timestamp'].iloc[0]
    last_dist = 0
    
    for i in range(1, total_km + 1):
        # Suchen desersten Punktes, der über der Kilometer-Marke liegt
        mask = df['total_dist_km'] >= i
        checkpoint = df[mask].iloc[0]
        
        current_time = checkpoint['timestamp']
        # Zeit für diesen einen Kilometer
        duration = (current_time - last_time).total_seconds() / 60
        
        splits.append({
            "Kilometer": i,
            "Pace": f"{duration:.2f} min/km"
        })
        
        last_time = current_time
        
    return splits