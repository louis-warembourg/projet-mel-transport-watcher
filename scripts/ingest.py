from services import vlille
from services import emprunts
from database import repository
import logging
import argparse

logger = logging.getLogger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(description="Interfaces for ingestions.")
    parser.add_argument("--rentals-limit", type=int, default=10000, help="Ingest value for rentals")
    parser.add_argument("--page-size", type=int, default=500, help="500 is the maximum size per page")
    parser.add_argument("--skip-rentals", action="store_true", help="Whether or not the rental_ingestion function is executed")
    parser.add_argument("--skip-snapshot", action="store_true", help="Whether or not the snapshot_ingestion function is executed")
    return parser.parse_args()



def rental_ingestion(startIndex: int=0, limit=10000, page_size=500):
    rentals = emprunts.fetch_several_rentals(startIndex, limit, page_size)
    repository.save_rentals(rentals, repository.DEFAULT_DB_PATH)
    logger.info(f"Rental ingestion :: {len(rentals)} items recovered --- Start index : {startIndex}")

def snapshot_ingestion(limit=500, for_service_use_only=False):
    snapshot = vlille.fetch_vlille_data(limit, for_service_use_only)
    repository.save_snapshot(snapshot, repository.DEFAULT_DB_PATH)
    logger.info(f"Updates ingestion :: {len(snapshot)} items recovered")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    repository.init_db(repository.DEFAULT_DB_PATH)
    args = parse_args()
    if(not args.skip_rentals):
        rental_ingestion(repository.get_rentals_count(repository.DEFAULT_DB_PATH), limit=args.rentals_limit, page_size=args.page_size)
    if (not args.skip_snapshot):
        snapshot_ingestion()
    rentals_count = repository.get_rentals_count(repository.DEFAULT_DB_PATH)  
    logger.info(f"Total rentals in DB : {rentals_count}")
