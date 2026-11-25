from datetime import datetime, timezone
from pathlib import Path
import services.vlille
import services.emprunts
import sqlite3

DEFAULT_DB_PATH = Path("data/vlille.db")

def init_db(db_path: Path | str = DEFAULT_DB_PATH):
    with get_connexion(db_path) as connexion:
        cursor = connexion.cursor()

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS stations (
            id_station INTEGER PRIMARY KEY,
            nom TEXT NOT NULL,
            adresse TEXT,
            commune TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            avec_tpe INTEGER NOT NULL
        )
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS releves_vlille (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_station INTEGER,
            horodatage TEXT,
            velo_dispo INTEGER NOT NULL,
            place_dispo INTEGER NOT NULL,
            etat TEXT NOT NULL,
            FOREIGN KEY (id_station) REFERENCES stations(id_station)
        )
        ''')

        cursor.execute('''
        CREATE TABLE IF NOT EXISTS emprunts_vlille (
            id_emprunt INTEGER PRIMARY KEY,
            jour_emprunt TEXT NOT NULL,
            date_heure_debut TEXT NOT NULL,
            date_heure_arrivee TEXT NOT NULL,
            id_station_depart INTEGER NOT NULL,
            nom_station_depart TEXT NOT NULL,
            id_station_arrivee INTEGER NOT NULL,
            nom_station_arrivee TEXT NOT NULL,
            commune_depart TEXT NOT NULL,
            commune_arrivee TEXT NOT NULL
        )
        ''')
    connexion.close()

def save_emprunts(emprunts, db_path: Path | str = DEFAULT_DB_PATH):
    with get_connexion(db_path) as connexion:
        cursor = connexion.cursor()

        cursor.executemany('''
        INSERT OR IGNORE INTO emprunts_vlille VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) 
        ''', [(emprunt.id_emprunt, emprunt.jour_emprunt, emprunt.date_heure_debut, emprunt.date_heure_arrivee, emprunt.id_station_depart, emprunt.nom_station_depart, emprunt.id_station_arrivee, emprunt.nom_station_arrivee, emprunt.commune_depart, emprunt.commune_arrivee) for emprunt in emprunts]
        )
    connexion.close()

def get_connexion(db_path: Path | str = DEFAULT_DB_PATH):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    connexion = sqlite3.connect(db_path)
    connexion.execute("PRAGMA foreign_keys = ON;")
    return connexion


def save_releve(stations, db_path: Path | str = DEFAULT_DB_PATH):
    horodatage = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with get_connexion(db_path) as connexion:
        cursor = connexion.cursor()
        cursor.executemany('''
        INSERT INTO stations (id_station, nom, adresse, commune, latitude, longitude, avec_tpe) VALUES (?, ?, ?, ?, ?, ?, ?) ON 
        CONFLICT(id_station) DO UPDATE SET nom = excluded.nom, adresse = excluded.adresse, commune = excluded.commune, 
        latitude = excluded.latitude, longitude = excluded.longitude, avec_tpe = excluded.avec_tpe
        ''', [(station.id_station, station.nom, station.adresse, station.commune, station.latitude, station.longitude, 1 if station.avec_tpe else 0) for station in stations]
        )

        cursor.executemany('''
        INSERT INTO releves_vlille (id_station, horodatage, velo_dispo, place_dispo, etat) VALUES (?, ?, ?, ?, ?)
        ''', [(station.id_station, horodatage, station.velos_dispo, station.places_dispo, station.etat) for station in stations])
    connexion.close()


if __name__ == "__main__":

    stations = services.vlille.fetch_vlille_data(limit=500, uniquement_en_service=False)
    save_releve(stations, DEFAULT_DB_PATH)
    with get_connexion(DEFAULT_DB_PATH) as connexion:
        cursor = connexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM stations")
        total = cursor.fetchone()[0]
        print(total)

        cursor.execute("SELECT COUNT(*) FROM releves_vlille")
        total = cursor.fetchone()[0]
        print(total)
    connexion.close()