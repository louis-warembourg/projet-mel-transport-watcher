import math
from collections import defaultdict
from services.vlille import StationVlille
from services.routing import get_itineraire_pieton


def filtrer_par_commune(stations: list[StationVlille], commune: str) -> list[StationVlille]:
    """Filtre les stations d'une commune donnée (insensible à la casse)."""
    cible = commune.strip().lower()
    return [s for s in stations if s.commune.strip().lower() == cible]


def detecter_stations_critiques(stations: list[StationVlille]) -> dict[str, list[StationVlille]]:
    """Identifie les stations actives vides ou saturées nécessitant une régulation."""
    return {
        "vides": [s for s in stations if s.est_vide],
        "saturees": [s for s in stations if s.est_saturee],
    }

def statistiques_par_commune(stations: list[StationVlille]) -> dict[str, dict[str, float | int]]:
    """Calcule les indicateurs agrégés par commune pour les stations en service."""
    groupes: dict[str, list[StationVlille]] = defaultdict(list)
    for s in stations:
        if s.etat == "EN SERVICE":
            groupes[s.commune].append(s)

    stats: dict[str, dict[str, float | int]] = {}
    for commune, liste in sorted(groupes.items()):
        total_velos = sum(s.velos_dispo for s in liste)
        total_places = sum(s.places_dispo for s in liste)
        capacite_commune = sum(s.capacite_totale for s in liste)

        taux_global = round((total_velos / capacite_commune) * 100, 1) if capacite_commune > 0 else 0.0
        
        taux_moyen_station = round(sum(s.taux_remplissage for s in liste) / len(liste), 1) if liste else 0.0

        stats[commune] = {
            "nb_stations": len(liste),
            "velos_dispo": total_velos,
            "places_dispo": total_places,
            "taux_global": taux_global,
            "taux_moyen_station": taux_moyen_station,
            "nb_stations_vides": sum(1 for s in liste if s.est_vide),
            "nb_stations_saturees": sum(1 for s in liste if s.est_saturee),
        }
    return stats

def calculate_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculates the great circle distance (Haversine) in km between two GPS points."""
    rayon_terre_km = 6371.0

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(rayon_terre_km * c, 3)


def find_stations_near(stations: list[StationVlille], latitude: float, longitude: float, limite: int = 3, min_velos: int = 1, min_places: int = 1)-> list[tuple[StationVlille, float]]:
    """
    Returns the N stations closest to a GPS position, along with their distances in km
    """
    resultats: list[tuple[StationVlille, float]] = []

    for s in stations:
        if s.etat != "EN SERVICE" or s.latitude is None or s.longitude is None:
            continue
        if s.velos_dispo < min_velos or s.places_dispo < min_places:
            continue

        dist = calculate_distance_km(latitude, longitude, s.latitude, s.longitude)
        resultats.append((s, dist))

    resultats.sort(key=lambda item: item[1])
    return resultats[:limite]


def find_stations_near_gps(stations: list[StationVlille], latitude : float, longitude: float, limite: int = 3, min_velos: int = 0, min_places: int = 0)-> list[dict]:
    """
    Find the nearest station based on actual walking time:
    1. Select the top 6 candidates per bird’s flight (haversine)
    2. Calculates the actual walking route using OSRM and returns the walking time.
    """
    candidates = find_stations_near(stations, latitude, longitude, limite=6, min_velos=min_velos, min_places=min_places)
    real_result = []
    for station, dist_oiseau in candidates:
        itineraire = get_itineraire_pieton(latitude, longitude, station.latitude, station.longitude)
        if itineraire is not None:
            real_dist_km, duree_min = itineraire
            mode = "GPS (OSRM)"
        else:
            real_dist_km = dist_oiseau
            duree_min = round((dist_oiseau/4.5) * 60, 1)
            mode = "Estimation (vol d'oiseau)"

        real_result.append({"station": station, "distance_km": real_dist_km, "duree_min": duree_min, "mode": mode})

    real_result.sort(key=lambda item: item["duree_min"])
    return real_result[:limite]





if __name__ == "__main__":
    from services.vlille import fetch_vlille_data

    print("=== TEST ANALYTICS V'LILLE ===")
    stations = fetch_vlille_data(limit=500, for_service_use_only=True)

    critiques = detecter_stations_critiques(stations)
    print(f"\nAlertes globales : {len(critiques['vides'])} stations vides | {len(critiques['saturees'])} stations saturées")
    if critiques["vides"]:
        print("  Exemples vides :", ", ".join(s.nom for s in critiques["vides"][:3]))
    if critiques["saturees"]:
        print("  Exemples saturées :", ", ".join(s.nom for s in critiques["saturees"][:3]))

    print("\n=== STATISTIQUES PAR COMMUNE ===")
    stats = statistiques_par_commune(stations)
    for commune, data in stats.items():
        print(
            f"- {commune} ({data['nb_stations']} stations) : "
            f"{data['velos_dispo']} vélos / {data['places_dispo']} places "
            f"| Remplissage : {data['taux_global']}% (moy. station : {data['taux_moyen_station']}%)"
        )

    print("\n=== STATIONS PROCHES DE GARE LILLE FLANDRES (avec >= 1 vélo) ===")
    proches = find_stations_near(stations, latitude=50.6365, longitude=3.0698, limite=3, min_velos=1)
    for station, distance_km in proches:
        print(
            f"- {station.nom} ({int(distance_km * 1000)} m) : "
            f"{station.velos_dispo} vélos / {station.places_dispo} places"
        )    


    print("\n=== STATIONS PROCHES EN TEMPS RÉEL PIÉTON (Gare Lille Flandres, >= 1 vélo) ===")
    proches_gps = find_stations_near_gps(
        stations, latitude=50.6365, longitude=3.0698, limite=3, min_velos=1
    )
    for item in proches_gps:
        st = item["station"]
        print(
            f"- {st.nom} : {int(item['distance_km'] * 1000)} m | "
            f"{item['duree_min']} min à pied [{item['mode']}] "
            f"({st.velos_dispo} vélos / {st.places_dispo} places)"
        )