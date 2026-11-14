from dataclasses import dataclass
import requests

BASE_URL = "https://data.lillemetropole.fr/geoserver/ogc/features/v1/collections/dsp_ilevia:vlille_temps_reel/items"


@dataclass
class StationVlille:
    id_station: int
    nom: str
    adresse: str
    commune: str
    velos_dispo: int
    places_dispo: int
    etat: str
    avec_tpe: bool
    latitude: float | None
    longitude: float | None
    mise_a_jour: str

    @property
    def capacite_totale(self) -> int:
        """Retourne le nombre total de bornettes actives sur la station."""
        return self.velos_dispo + self.places_dispo

    @property
    def taux_remplissage(self) -> float:
        """Retourne le pourcentage de vélos disponibles (entre 0.0 et 100.0)."""
        if self.capacite_totale == 0:
            return 0.0
        return round((self.velos_dispo / self.capacite_totale) * 100, 1)

    @property
    def est_vide(self) -> bool:
        return self.etat == "EN SERVICE" and self.velos_dispo == 0

    @property
    def est_saturee(self) -> bool:
        return self.etat == "EN SERVICE" and self.places_dispo == 0


def fetch_vlille_data(limit: int = 500, uniquement_en_service: bool = False) -> list[StationVlille]:
    """
    Récupère l'état en temps réel des stations V'Lille via l'API OGC de la MEL.
    """
    params = {
        "f": "application/json",
        "limit": limit,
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
    stations: list[StationVlille] = []

    for feature in features:
        props = feature.get("properties") or {}
        etat = props.get("etat") or "INCONNU"

        if uniquement_en_service and etat != "EN SERVICE":
            continue

        stations.append(
            StationVlille(
                id_station=int(props.get("identifiant_station") or 0),
                nom=props.get("nom") or "Station inconnue",
                adresse=props.get("adresse") or "",
                commune=props.get("commune") or "Non précisée",
                velos_dispo=int(props.get("nb_velos_dispo") or 0),
                places_dispo=int(props.get("nb_places_dispo") or 0),
                etat=etat,
                avec_tpe=(props.get("type") == "AVEC TPE"),
                latitude=props.get("y"),
                longitude=props.get("x"),
                mise_a_jour=props.get("date_modification") or "",
            )
        )

    return stations


if __name__ == "__main__":
    print("=== TEST SERVICE V'LILLE (TEMPS RÉEL) ===")
    try:
        donnees = fetch_vlille_data(limit=500, uniquement_en_service=True)
        print(f"{len(donnees)} stations récupérées.\n")
        for station in donnees[:5]:
            tpe_info = "CB/TPE" if station.avec_tpe else "Sans TPE"
            print(
                f"{station.nom} ({station.commune}) [{tpe_info}] : "
                f"{station.velos_dispo} vélos / {station.places_dispo} places"
            )
    except RuntimeError as err:
        print(f"Échec de récupération : {err}")