import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE_FOLDER = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_FOLDER, "movies.db")

MOVIE_FOLDER = os.path.join(BASE_DIR, "movies")
THUMBNAIL_FOLDER = os.path.join(BASE_DIR, "thumbnails")

ALLOWED_EXTENSIONS = {
    "mp4",
    "mkv",
    "avi",
    "mov"
}

# ===========================
# TMDb API Key
# ===========================

TMDB_API_KEY = "9442d55ffb1062cbd604561992fe11ce"

# Create folders automatically
os.makedirs(DATABASE_FOLDER, exist_ok=True)
os.makedirs(MOVIE_FOLDER, exist_ok=True)
os.makedirs(THUMBNAIL_FOLDER, exist_ok=True)