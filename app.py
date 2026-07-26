import os
import bcrypt
from datetime import datetime
from collections import defaultdict
from tmdb import (
    get_trending_movies,
    search_movies as search_tmdb,
    get_movie_details,
    get_movie_trailer,
    get_movie_credits,
    get_recommendations,
    get_similar_movies,
)

from database import (
    add_favorite,
    remove_favorite,
    get_favorites,
)

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    send_from_directory,
    flash,
    session
)

from werkzeug.utils import secure_filename

from config import (
    MOVIE_FOLDER,
    THUMBNAIL_FOLDER,
    ALLOWED_EXTENSIONS
)
from database import (
    create_database,
    insert_movie,
    get_movies,
    search_movies as search_movies_db,
    create_user,
    get_user,
    movie_count,
    get_movie_by_id,
    update_movie_by_id,
    delete_movie_by_id,
    get_continue_watching,
    save_progress,
    get_all_users,
    user_count,
    delete_user
)
from thumbnail import generate_thumbnail


app = Flask(__name__)
app.secret_key = "moviehub_secret_key"

# Create database automatically
create_database()


def allowed_file(filename):
    return (
        "." in filename and
        filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )
@app.route("/")
def index():

    try:
        trending = get_trending_movies()
    except Exception:
        trending = []

    movies = get_movies()

    # Continue Watching
    continue_movies = []
    history = []
    movie_dict = {}

    for movie in movies:
        movie_dict[movie[0]] = movie

    if "user_id" in session:
        history = get_continue_watching(session["user_id"])

    for item in history:

        movie_id = item[0]
        progress = item[1]

        if movie_id in movie_dict:

            percent = min((progress / 7200) * 100, 100)

            continue_movies.append({
                "movie": movie_dict[movie_id],
                "progress": progress,
                "percent": percent
            })

    # Hero
    featured_movies = trending[:5] if trending else []
    featured = featured_movies[0] if featured_movies else None

    # Genre Wise Movies
    genre_movies = defaultdict(list)

    for movie in movies:

        genre = movie[2] if movie[2] else "Other"

        genres = [g.strip() for g in genre.split(",")]

        for g in genres:
            genre_movies[g].append(movie)

    return render_template(
        "index.html",
        movies=movies,
        genre_movies=genre_movies,
        trending=trending,
        featured=featured,
        continue_movies=continue_movies
    )
@app.route("/search")
def search():

    query = request.args.get("q", "").strip()

    if not query:
        return redirect(url_for("index"))

    # Search uploaded movies first
    local_movies = search_movies_db(query)

    # If found locally, don't call TMDb
    if local_movies:
        return render_template(
            "search.html",
            query=query,
            movies=local_movies,
            tmdb_movies=[]
        )

    # Only search TMDb if nothing is found locally
    tmdb_movies = search_tmdb(query)

    return render_template(
        "search.html",
        query=query,
        movies=[],
        tmdb_movies=tmdb_movies
    )
    # Otherwise search TMDb
    try:
        tmdb_movies = search_movies(query)
    except Exception as e:
        print("TMDb Error:", e)
        tmdb_movies = []

    return render_template(
        "search.html",
        query=query,
        movies=[],
        tmdb_movies=tmdb_movies
    )
@app.route("/trailer/<int:movie_id>")
def trailer(movie_id):

    details = get_movie_details(movie_id)

    trailer_url = get_movie_trailer(movie_id)

    youtube_id = None

    if trailer_url:
        youtube_id = trailer_url.split("v=")[-1]

    return render_template(
        "trailer.html",
        movie=details,
        youtube_id=youtube_id
    )
@app.route("/admin")
def admin():

    # Only allow logged-in admins
    if "user" not in session or not session.get("is_admin"):
        flash("Access denied.")
        return redirect(url_for("login"))

    movies = get_movies()

    total_movies = movie_count()

    total_users = user_count()

    return render_template(
        "admin.html",
        movies=movies,
        total_movies=total_movies,
        total_users=total_users
    )
@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        title = request.form["title"]

        genre = request.form["genre"]

        language = request.form.get("language", "")

        year = request.form["year"]

        rating = request.form.get("rating", "")

        duration = request.form.get("duration", "")

        description = request.form.get("description", "")

        thumbnail = request.files["thumbnail"]

        movie = request.files["movie"]

        if movie.filename == "":

            flash("Please select a movie.")

            return redirect(request.url)

        if thumbnail.filename == "":

            flash("Please select a poster image.")

            return redirect(request.url)

        if movie and allowed_file(movie.filename):

            movie_filename = secure_filename(movie.filename)

            movie_path = os.path.join(
                MOVIE_FOLDER,
                movie_filename
            )

            movie.save(movie_path)

            thumbnail_filename = secure_filename(
                thumbnail.filename
            )

            thumbnail.save(
                os.path.join(
                    THUMBNAIL_FOLDER,
                    thumbnail_filename
                )
            )

            insert_movie(
                title=title,
                genre=genre,
                year=year,
                filename=movie_filename,
                thumbnail=thumbnail_filename,
                upload_date=datetime.now().strftime("%Y-%m-%d"),
                language=language,
                duration=duration,
                rating=rating,
                description=description
            )

        flash("Movie uploaded successfully!")

        return redirect(url_for("index"))

    return render_template("upload.html")
@app.route("/admin/dashboard")
def admin_dashboard():

    if "user" not in session:
        flash("Please login first.")
        return redirect(url_for("login"))

    if not session.get("is_admin"):
        flash("Access denied.")
        return redirect(url_for("index"))

    movies = get_movies()

    return render_template(
        "admin_dashboard.html",
        movies=movies,
        total_movies=movie_count(),
        total_users=user_count()
    )

@app.route("/watch/<filename>")
def watch(filename):

    movie = None

    for m in get_movies():

        if m[4] == filename:
            movie = m
            break

    return render_template(
        "watch.html",
        filename=filename,
        movie=movie
    )
@app.route("/save_progress", methods=["POST"])
def save_movie_progress():

    if "user_id" not in session:
        return "Not Logged In"

    movie_id = request.form["movie_id"]
    progress = request.form["progress"]

    save_progress(
        session["user_id"],
        movie_id,
        progress
    )

    return "OK"


@app.route("/movies/<filename>")
def movie(filename):

    return send_from_directory(
        MOVIE_FOLDER,
        filename
    )


@app.route("/thumbnails/<filename>")
def thumbnail(filename):

    return send_from_directory(
        THUMBNAIL_FOLDER,
        filename
    )

@app.route("/dashboard")
def dashboard():

    # User must be logged in
    if "user" not in session:
        return redirect(url_for("login"))

    # Only admin can enter
    if session.get("role") != "admin":
        flash("Access Denied!")
        return redirect(url_for("index"))

    movies = get_movies()
    users = get_all_users()

    return render_template(
        "dashboard.html",
        movies=movies,
        users=users,
        total_movies=movie_count(),
        total_users=user_count()
    )

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        # Check if email already exists
        if get_user(email):

            flash("Email already registered.")
            return redirect(url_for("register"))

        # Encrypt password
        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        create_user(
            username,
            email,
            hashed_password
        )

        flash("Registration successful! Please login.")

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = get_user(email)

        if user:

            if bcrypt.checkpw(
                password.encode("utf-8"),
                user[3].encode("utf-8")
            ):

                session["user"] = user[1]
                session["user_id"] = user[0]
                session["is_admin"] = (user[4].lower() == "admin")
                flash("Login Successful!")

                return redirect(url_for("index"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully.")

    return redirect(url_for("index"))

@app.route("/delete/<int:id>")
def delete(id):

    if "user" not in session:
        return redirect(url_for("login"))

    delete_movie_by_id(id)

    flash("Movie deleted successfully.")

    return redirect(url_for("dashboard"))

@app.route("/delete_user/<int:id>")
def remove_user(id):

    if "user" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        flash("Access Denied!")
        return redirect(url_for("index"))

    delete_user(id)

    flash("User deleted successfully!")

    return redirect(url_for("dashboard"))

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    if "user" not in session:

        return redirect(url_for("login"))

    movie = get_movie_by_id(id)

    if request.method == "POST":

        title = request.form["title"]
        genre = request.form["genre"]
        year = request.form["year"]

        update_movie_by_id(
            id,
            title,
            genre,
            year
        )

        flash("Movie updated successfully.")

        return redirect(url_for("dashboard"))

    return render_template(
        "edit_movie.html",
        movie=movie
    )

@app.route("/landing")
def landing():
    return render_template("landing.html")

@app.route("/movie/<int:movie_id>")
def movie_details(movie_id):

    movie = get_movie_details(movie_id)

    trailer = get_movie_trailer(movie_id)

    credits = get_movie_credits(movie_id)

    recommendations = get_recommendations(movie_id)

    similar = get_similar_movies(movie_id)

    cast = credits.get("cast", [])[:10] if credits else []

    director = None

    if credits:
        for person in credits.get("crew", []):
            if person["job"] == "Director":
                director = person["name"]
                break

    return render_template(
        "movie_details.html",
        movie=movie,
        trailer=trailer,
        cast=cast,
        director=director,
        recommendations=recommendations,
        similar=similar
    )
@app.route("/favorite/add/<int:movie_id>")
def favorite_add(movie_id):

    if "user_id" not in session:
        flash("Please login first.")
        return redirect(url_for("login"))

    add_favorite(session["user_id"], movie_id)

    flash("Movie added to My List!")

    return redirect(request.referrer or url_for("index"))
@app.route("/favorite/remove/<int:movie_id>")
def favorite_remove(movie_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    remove_favorite(session["user_id"], movie_id)

    flash("Movie removed from My List.")

    return redirect(url_for("favorites"))
@app.route("/favorites")
def favorites():

    if "user_id" not in session:
        return redirect(url_for("login"))

    movies = get_favorites(session["user_id"])

    return render_template(
        "favorites.html",
        movies=movies
    )

if __name__ == "__main__":

    # Ensure required folders exist
    os.makedirs(MOVIE_FOLDER, exist_ok=True)
    os.makedirs(THUMBNAIL_FOLDER, exist_ok=True)

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )