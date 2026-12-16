from app.database import run
from app.repositories.user_repository import initialize

if __name__ == "__main__":
    run(initialize)
    print("Users collection and unique email index ready.")
