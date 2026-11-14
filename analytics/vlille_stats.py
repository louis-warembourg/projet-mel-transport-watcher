from collections import defaultdict
from services.vlille import StationVlille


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


