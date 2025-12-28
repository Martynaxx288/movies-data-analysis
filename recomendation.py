import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import ast


df = pd.read_csv('movies_data_clean.csv')



# Zamień stringi list na prawdziwe listy
def parse_tags(tags_str):
    try:
        # Usuń nawiasy kwadratowe i apostrofy, podziel po przecinkach
        if isinstance(tags_str, str):
            tags = tags_str.replace('[', '').replace(']', '').replace("'", '').split(',')
            return ' '.join([tag.strip() for tag in tags])
        return ''
    except:
        return ''


df['tags_text'] = df['tags'].apply(parse_tags)

# STWÓRZ WEKTORY TF-IDF

tfidf = TfidfVectorizer(stop_words='english')
tfidf_matrix = tfidf.fit_transform(df['tags_text'])

# OBLICZ MACIERZ PODOBIEŃSTW
cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)


# FUNKCJA REKOMENDACJI
def get_recommendations(movie_title, top_n=10):
    """
    Zwraca top N rekomendacji dla danego filmu
    """
    # Znajdź film w bazie
    matches = df[df['title'].str.contains(movie_title, case=False, na=False)]

    if len(matches) == 0:
        print(f"Nie znaleziono filmu: {movie_title}")
        return None

    if len(matches) > 1:
        print(f"\nZnaleziono {len(matches)} filmów:")
        for idx, row in matches.iterrows():
            print(f"  - {row['title']} ({row['year']})")
        print(f"\nUżywam pierwszego: {matches.iloc[0]['title']}")

    # Weź pierwszy wynik
    idx = matches.index[0]
    movie_info = df.iloc[idx]

    print(f"FILM: {movie_info['title']} ({movie_info['year']})")
    print(f"Ocena:  {movie_info['rating']}")
    print(f"Reżyser: {movie_info['director']}")
    print(f"Tagi: {movie_info['tags'][:100]}")

    # Pobierz podobieństwa dla tego filmu
    sim_scores = list(enumerate(cosine_sim[idx]))

    # Sortuj po podobieństwie (pomijając sam film)
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:top_n + 1]

    # Pobierz indeksy filmów
    movie_indices = [i[0] for i in sim_scores]
    similarities = [i[1] for i in sim_scores]

    # Zwróć rekomendacje
    recommendations = df.iloc[movie_indices].copy()
    recommendations['similarity'] = similarities

    return recommendations[['title', 'year', 'rating', 'director', 'tags', 'similarity']]



print("\nWpisz nazwę filmu (lub 'quit' aby wyjść):\n")

while True:
    user_input = input("Film: ").strip()

    if user_input.lower() in ['quit', 'exit', 'q']:
        print("Koniec")
        break

    if not user_input:
        continue

    recs = get_recommendations(user_input, top_n=10)
    if recs is not None:
        print("\nREKOMENDACJE:")
        for i, row in recs.iterrows():
            tags_list = parse_tags(row['tags']).split()[:5]
            tags_str = ', '.join(tags_list)
            print(f"{row['similarity'] * 100:5.1f}% - {row['title']} ({row['year']}) {row['rating']}")
            print(f"       Tagi: {tags_str}\n")

    print("\n" + "-" * 80 + "\n")