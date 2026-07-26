from database import create_database, insert_movie, get_movies

create_database()

insert_movie(
    "Avengers",
    "Action",
    2019,
    "avengers.mp4",
    "avengers.jpg",
    "2026-07-23"
)

movies = get_movies()

print(movies)