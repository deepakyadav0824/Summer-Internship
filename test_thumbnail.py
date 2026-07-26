from thumbnail import generate_thumbnail

video = "movies/sample.mp4"

thumbnail = generate_thumbnail(video, "thumbnails")

print("Generated:", thumbnail)
