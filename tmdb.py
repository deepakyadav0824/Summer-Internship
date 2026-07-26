import requests
from config import TMDB_API_KEY

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"


def api_request(endpoint, params=None):
    """
    Generic TMDb request function
    """
    if params is None:
        params = {}

    params["api_key"] = TMDB_API_KEY

    url = f"{BASE_URL}{endpoint}"

    try:
        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as e:
        print("TMDb Error:", e)
        return None


# -------------------------------------------------------
# Trending Movies
# -------------------------------------------------------

def get_trending_movies():
    data = api_request("/trending/movie/week")

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Search Movies
# -------------------------------------------------------

def search_movies(query):

    if not query:
        return []

    data = api_request(
        "/search/movie",
        {
            "query": query
        }
    )

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Movie Details
# -------------------------------------------------------

def get_movie_details(movie_id):

    return api_request(
        f"/movie/{movie_id}"
    )


# -------------------------------------------------------
# Movie Trailer
# -------------------------------------------------------

def get_movie_trailer(movie_id):

    data = api_request(
        f"/movie/{movie_id}/videos"
    )

    if not data:
        return None

    videos = data.get("results", [])

    # Official Trailer
    for video in videos:

        if (
            video.get("site") == "YouTube"
            and video.get("type") == "Trailer"
        ):

            return f"https://www.youtube.com/watch?v={video['key']}"

    # Teaser fallback
    for video in videos:

        if (
            video.get("site") == "YouTube"
            and video.get("type") == "Teaser"
        ):

            return f"https://www.youtube.com/watch?v={video['key']}"

    return None


# -------------------------------------------------------
# Movie Credits
# -------------------------------------------------------

def get_movie_credits(movie_id):

    data = api_request(
        f"/movie/{movie_id}/credits"
    )

    if data:
        return data

    return {
        "cast": [],
        "crew": []
    }


# -------------------------------------------------------
# Recommendations
# -------------------------------------------------------

def get_recommendations(movie_id):

    data = api_request(
        f"/movie/{movie_id}/recommendations"
    )

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Similar Movies
# -------------------------------------------------------

def get_similar_movies(movie_id):

    data = api_request(
        f"/movie/{movie_id}/similar"
    )

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Popular Movies
# -------------------------------------------------------

def get_popular_movies():

    data = api_request("/movie/popular")

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Top Rated Movies
# -------------------------------------------------------

def get_top_rated_movies():

    data = api_request("/movie/top_rated")

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Upcoming Movies
# -------------------------------------------------------

def get_upcoming_movies():

    data = api_request("/movie/upcoming")

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Now Playing
# -------------------------------------------------------

def get_now_playing():

    data = api_request("/movie/now_playing")

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Genres
# -------------------------------------------------------

def get_genres():

    data = api_request("/genre/movie/list")

    if data:
        return data.get("genres", [])

    return []


# -------------------------------------------------------
# Movies by Genre
# -------------------------------------------------------

def discover_by_genre(genre_id):

    data = api_request(
        "/discover/movie",
        {
            "with_genres": genre_id
        }
    )

    if data:
        return data.get("results", [])

    return []


# -------------------------------------------------------
# Image URL Helper
# -------------------------------------------------------

def poster_url(path):

    if not path:
        return ""

    return IMAGE_URL + path
