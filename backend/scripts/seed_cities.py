from app.database import run
from app.repositories.city_repository import seed

if __name__ == "__main__":
    run(seed)
