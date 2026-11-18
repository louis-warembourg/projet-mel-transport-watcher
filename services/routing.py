import requests

OSRM_FOOT_URL = "https://routing.openstreetmap.de/routed-foot/route/v1/foot"


def get_itineraire_pieton(lat_depart: float, lon_depart: float, lat_arrivee: float, lon_arrivee: float) -> tuple[float, float] | None:
    """
    Interroge OSRM pour obtenir la distance réelle à pied (en km)
    et la durée estimée (en minutes) entre deux points GPS.
    Retourne None si le service de routage est indisponible.
    """
    # Attention : OSRM attend longitude,latitude (et non latitude,longitude)
    coordonnees = f"{lon_depart},{lat_depart};{lon_arrivee},{lat_arrivee}"
    url = f"{OSRM_FOOT_URL}/{coordonnees}"
    params = {"overview": "false"}

    try:
        with requests.Session() as session:
            response = session.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
    except (requests.exceptions.RequestException, ValueError):
        return None

    routes = data.get("routes", [])
    if not routes:
        return None

    distance_km = round(routes[0]["distance"] / 1000, 3)
    duree_minutes = round(routes[0]["duration"] / 60, 1)
    return distance_km, duree_minutes


if __name__ == "__main__":
    print("=== TEST ROUTAGE PIÉTON (OSRM) ===")
    # Coordonnées Gare Lille Flandres -> Grande Place de Lille
    lat_gare, lon_gare = 50.6365, 3.0698
    lat_place, lon_place = 50.6369, 3.0635

    resultat = get_itineraire_pieton(lat_gare, lon_gare, lat_place, lon_place)

    if resultat is not None:
        distance_km, duree_min = resultat
        print(f"Itinéraire trouvé : {int(distance_km * 1000)} mètres ({distance_km} km)")
        print(f"Temps de marche estimé : {duree_min} minutes")
    else:
        print("Échec : le service OSRM n'a pas répondu ou aucun itinéraire n'a été trouvé.")