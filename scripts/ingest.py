from datetime import datetime, timezone
from pathlib import Path
from services import vlille
from services import emprunts
from database import repository
import sqlite3

def rental_ingestion(startIndex: int=0, limit=10000, page_size=500):
    rentals = emprunts.fetch_several_rentals(startIndex, limit, page_size)
    repository.save_rentals(rentals, repository.DEFAULT_DB_PATH)
    print("Save rentals data ...")

def releves_ingestion(limit=500, for_service_use_only=False):
    releves = vlille.fetch_vlille_data(limit, for_service_use_only)
    repository.save_snapshot(releves, repository.DEFAULT_DB_PATH)
    print("Save releves data ...")


if __name__ == "__main__":
    repository.init_db(repository.DEFAULT_DB_PATH)
    rental_ingestion(repository.get_rentals_count(repository.DEFAULT_DB_PATH), limit=30000, page_size=500)
    releves_ingestion()
