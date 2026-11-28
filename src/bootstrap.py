import io
import zipfile
from urllib.request import urlopen
from src.database import DATA_DIR, DB_PATH, build_database

DATA_URL = (
    "https://archive.ics.uci.edu/static/public/"
    "352/online+retail.zip"
)


def initialize_database():
    if DB_PATH.exists():
        return

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not list(DATA_DIR.glob("*.xlsx")):
        with urlopen(DATA_URL, timeout=120) as response:
            archive = zipfile.ZipFile(
                io.BytesIO(response.read())
            )

        for name in archive.namelist():
            if name.lower().endswith(".xlsx"):
                destination = DATA_DIR / "Online Retail.xlsx"
                destination.write_bytes(archive.read(name))
                break

    build_database()
