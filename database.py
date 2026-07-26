import sqlite3
from config import DATABASE_PATH


# ======================================================
# DATABASE CONNECTION
# ======================================================

def get_connection():
    """Create and return database connection."""
    return sqlite3.connect(DATABASE_PATH)


# ======================================================
# CREATE TABLES
# ======================================================

def create_database():

    conn = get_connection()
    cursor = conn.cursor()

    # Movies table
    cursor.execute("""
CREATE TABLE IF NOT EXISTS movies(
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL,

    genre TEXT NOT NULL,

    year INTEGER,

    language TEXT,

    duration TEXT,

    rating REAL,

    description TEXT,

    filename TEXT NOT NULL,

    thumbnail TEXT,

    upload_date TEXT
)
""")

    # Users table
    cursor.execute("""
CREATE TABLE IF NOT EXISTS favorites(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    UNIQUE(user_id, movie_id)
)
""")
    # Watch History Table
    cursor.execute("""
CREATE TABLE IF NOT EXISTS watch_history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    movie_id INTEGER,
    progress INTEGER DEFAULT 0,
    last_watched TEXT
)
""")
    # Watch Progress Table
    cursor.execute("""
CREATE TABLE IF NOT EXISTS watch_progress (

    user_id INTEGER,

    movie_id INTEGER,

    progress REAL,

    PRIMARY KEY(user_id, movie_id)

)
""")
    conn.commit()
    conn.close()


# ======================================================
# MOVIE FUNCTIONS
# ======================================================
def insert_movie(
    title,
    genre,
    year,
    filename,
    thumbnail,
    upload_date,
    language="",
    duration="",
    rating="",
    description=""
):

    conn = get_connection()
    cursor = conn.cursor()

    # Check if new columns exist
    cursor.execute("PRAGMA table_info(movies)")
    columns = [col[1] for col in cursor.fetchall()]

    if "language" in columns:

        cursor.execute("""
        INSERT INTO movies
        (
            title,
            genre,
            year,
            language,
            duration,
            rating,
            description,
            filename,
            thumbnail,
            upload_date
        )
        VALUES (?,?,?,?,?,?,?,?,?,?)
        """,
        (
            title,
            genre,
            year,
            language,
            duration,
            rating,
            description,
            filename,
            thumbnail,
            upload_date
        ))

    else:

        # Old database compatibility
        cursor.execute("""
        INSERT INTO movies
        (
            title,
            genre,
            year,
            filename,
            thumbnail,
            upload_date
        )
        VALUES (?,?,?,?,?,?)
        """,
        (
            title,
            genre,
            year,
            filename,
            thumbnail,
            upload_date
        ))

    conn.commit()
    conn.close()

def get_movies():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM movies
    ORDER BY id DESC
    """)

    movies = cursor.fetchall()

    conn.close()

    return movies


def get_movie(movie_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM movies WHERE id=?",
        (movie_id,)
    )

    movie = cursor.fetchone()

    conn.close()

    return movie


def search_movies(keyword):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM movies
    WHERE title LIKE ?
       OR genre LIKE ?
    """,
    (
        "%" + keyword + "%",
        "%" + keyword + "%"
    ))

    movies = cursor.fetchall()

    conn.close()

    return movies


def update_movie(movie_id, title, genre, year):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE movies
    SET
        title=?,
        genre=?,
        year=?
    WHERE id=?
    """,
    (
        title,
        genre,
        year,
        movie_id
    ))

    conn.commit()
    conn.close()


def delete_movie(movie_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM movies WHERE id=?",
        (movie_id,)
    )

    conn.commit()
    conn.close()


def movie_count():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM movies")

    total = cursor.fetchone()[0]

    conn.close()

    return total


# ======================================================
# USER FUNCTIONS
# ======================================================

def create_user(username, email, password, role="user"):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO users
    (
        username,
        email,
        password,
        role
    )
    VALUES (?,?,?,?)
    """,
    (
        username,
        email,
        password,
        role
    ))

    conn.commit()
    conn.close()


def get_user(email):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()

    conn.close()

    return user


def get_user_by_id(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id=?",
        (user_id,)
    )

    user = cursor.fetchone()

    conn.close()

    return user


def get_all_users():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM users
    ORDER BY id DESC
    """)

    users = cursor.fetchall()

    conn.close()

    return users


def user_count():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")

    total = cursor.fetchone()[0]

    conn.close()

    return total


def delete_user(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE id=?",
        (user_id,)
    )

    conn.commit()
    conn.close()


# ======================================================
# ADMIN HELPER FUNCTIONS
# ======================================================

def get_movie_by_id(movie_id):
    return get_movie(movie_id)


def update_movie_by_id(movie_id, title, genre, year):
    update_movie(movie_id, title, genre, year)


def delete_movie_by_id(movie_id):
    delete_movie(movie_id)


def add_favorite(user_id, movie_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT OR IGNORE INTO favorites(user_id, movie_id) VALUES (?, ?)",
        (user_id, movie_id)
    )

    conn.commit()
    conn.close()


def remove_favorite(user_id, movie_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM favorites WHERE user_id=? AND movie_id=?",
        (user_id, movie_id)
    )

    conn.commit()
    conn.close()


def get_favorites(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT movies.*
        FROM favorites
        JOIN movies
        ON favorites.movie_id = movies.id
        WHERE favorites.user_id = ?
    """, (user_id,))

    movies = cursor.fetchall()

    conn.close()

    return movies
# ============================
# WATCH HISTORY
# ============================

def save_progress(user_id, movie_id, progress):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id FROM watch_history
    WHERE user_id=? AND movie_id=?
    """, (user_id, movie_id))

    row = cursor.fetchone()

    if row:

        cursor.execute("""
        UPDATE watch_history
        SET progress=?, last_watched=datetime('now')
        WHERE id=?
        """, (progress, row[0]))

    else:

        cursor.execute("""
        INSERT INTO watch_history
        (user_id, movie_id, progress, last_watched)
        VALUES (?, ?, ?, datetime('now'))
        """, (user_id, movie_id, progress))

    conn.commit()
    conn.close()


def get_continue_watching(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT movie_id, progress
    FROM watch_history
    WHERE user_id=?
    ORDER BY last_watched DESC
    """, (user_id,))

    data = cursor.fetchall()

    conn.close()

    return data