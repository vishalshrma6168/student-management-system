titles = [
    {"title": "Movie A", "type": "Movie", "genre": "Drama", "year": 2020},
    {"title": "Series B", "type": "Series", "genre": "Comedy", "year": 2021},
    {"title": "Movie C", "type": "Movie", "genre": "Drama", "year": 2022},
    {"title": "Movie D", "type": "Movie", "genre": "Action", "year": 2022}
]

genres = {}
movies = 0
series = 0

for item in titles:
    genre = item["genre"]
    genres[genre] = genres.get(genre, 0) + 1

    if item["type"] == "Movie":
        movies += 1
    else:
        series += 1

print("Total Titles:", len(titles))
print("Movies:", movies)
print("Series:", series)
print("Genre Count:", genres)
print("Popular Genre:", max(genres, key=genres.get))
print("Latest Release:", max(titles, key=lambda x: x["year"])["title"])