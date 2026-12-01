from dataclasses import dataclass
import requests
import time

BASE_URL = "https://data.lillemetropole.fr/geoserver/ogc/features/v1/collections/dsp_ilevia:emprunt/items"


@dataclass
class EmpruntVlille:
    object_id: int 
    id_emprunt: int
    jour_emprunt : str
    date_heure_debut : str
    date_heure_arrivee : str
    id_station_depart : int
    nom_station_depart : str
    id_station_arrivee : int
    nom_station_arrivee : str
    code_insee_depart : int
    commune_depart : str
    code_insee_arrivee : int
    commune_arrivee : str


def fetch_rentals_vlille(limit: int = 500, startIndex: int = 0) -> list[EmpruntVlille]:
    """
    Retrieves bike rental statistics
    """
    params = {
        "f": "application/json",
        "limit": limit,
        "startIndex": startIndex
    }

    try:
        with requests.Session() as session:
            response = session.get(BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            payload = response.json()
    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Erreur réseau lors de l'appel à l'API MEL : {exc}") from exc
    except ValueError as exc:
        raise RuntimeError("Réponse JSON invalide reçue depuis l'API MEL.") from exc

    features = payload.get("features", [])
    stations: list[EmpruntVlille] = []
    
    for feature in features:
        props = feature.get("properties") or {}

        stations.append(
            EmpruntVlille(
                object_id=int(props.get("objectid") or 0),
                id_emprunt = int(props.get("id_emprunt") or 0),
                jour_emprunt = props.get("jour_emprunt") or "Jour inconnue",
                date_heure_debut = props.get("date_heure_debut") or "Heure de départ inconnue",
                date_heure_arrivee = props.get("date_heure_arrivee") or "heure d'arrivee inconnue",
                id_station_depart = int(props.get("id_station_depart") or 0),
                nom_station_depart = props.get("nom_station_depart") or "Station de départ inconnue",
                id_station_arrivee = int(props.get("id_station_arrivee") or 0),
                nom_station_arrivee = props.get("nom_station_arrivee") or "Station d'arrivee inconnue",
                code_insee_depart = int(props.get("code_insee_depart") or 0),
                commune_depart = props.get("commune_depart") or "Commune de départ inconnue",
                code_insee_arrivee = int(props.get("code_insee_arrivee") or 0),
                commune_arrivee = props.get("commune_arrivee") or "Commune d'arrivee inconnue",
            )
        )
    return stations

def fetch_several_rentals(startIndex: int=0, target_total: int= 5000, page_size: int = 500) -> list[EmpruntVlille]:
    all_rentals: list[EmpruntVlille] = []
    while len(all_rentals) < target_total:
        page = fetch_rentals_vlille(limit=page_size, startIndex= startIndex)
        if not page:
            break
        all_rentals.extend(page)
        startIndex += len(page)
        time.sleep(0.2)
    return all_rentals[:target_total]
    


if __name__ == "__main__":
    print("=== V'LILLE RENTALS TRIAL (FROM 2025) ===")
    try:
        data = fetch_several_rentals(target_total=10000, taille_page=500)
        print(f"{len(data)} recovered rentals.\n")
        for rental in data:
            print(f"{rental.jour_emprunt} : ({rental.date_heure_debut[11:-1]}) à {rental.nom_station_depart} ----- {rental.date_heure_arrivee[11:-1]} à {rental.nom_station_arrivee}")
    except RuntimeError as err:
        print(f"Recovery failed : {err}")