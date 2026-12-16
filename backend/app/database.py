from urllib.parse import urlsplit, parse_qsl
from threading import Lock
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import certifi
from .config import settings

client = None
lock = Lock()


class Unavailable(Exception):
    pass


def database():
    global client
    with lock:
        if client is None:
            uri = settings.mongodb_uri.get_secret_value()
            if not uri or "YOUR_CLUSTER" in uri:
                # Allow first-time Atlas setup while the live weather API is running.
                uri = type(settings)().mongodb_uri.get_secret_value()
            try:
                parts = urlsplit(uri)
                if (
                    parts.scheme != "mongodb+srv"
                    or not (parts.hostname or "").endswith(".mongodb.net")
                    or "YOUR_CLUSTER" in uri
                ):
                    raise Unavailable()
                if any(
                    k.lower()
                    in {
                        "tlsinsecure",
                        "tlsallowinvalidhostnames",
                        "tlsallowinvalidcertificates",
                        "tlsdisablecertificaterevocationcheck",
                        "tlsdisableocspendpointcheck",
                    }
                    or (k.lower() in {"tls", "ssl"} and v.lower() != "true")
                    for k, v in parse_qsl(parts.query)
                ):
                    raise Unavailable()
                client = MongoClient(
                    uri,
                    tls=True,
                    tlsCAFile=certifi.where(),
                    tz_aware=True,
                    maxPoolSize=25,
                    serverSelectionTimeoutMS=5000,
                    connectTimeoutMS=5000,
                    socketTimeoutMS=60000,
                )
            except Exception:
                raise Unavailable() from None
    return client[settings.mongodb_db_name]


def ping():
    database().command("ping")


def close():
    global client
    if client is not None:
        client.close()
        client = None


def run(fn):
    try:
        fn()
    except (Unavailable, PyMongoError) as e:
        raise SystemExit(
            f"Atlas unavailable or operation denied ({type(e).__name__}). Check backend/.env, user permissions and IP access."
        ) from None
    finally:
        close()
