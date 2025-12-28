import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import ast

df = pd.read_csv('movies_data_clean.csv')

# KONWERSJA TYPÓW
df['year'] = pd.to_numeric(df['year'], errors='coerce')
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')

# Konwersja list ze stringów
df['tags'] = df['tags'].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
df['actors'] = df['actors'].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
df['num_tags'] = df['tags'].apply(len)
df['num_actors'] = df['actors'].apply(len)
df['decade'] = (df['year'] // 10) * 10

#PODSTAWOWE STATYSTYKI
print("\n\nPODSTAWOWE STATYSTYKI:\n")
print(f"Średni rating: {df['rating'].mean():.2f}")
print(f"Najwyższy rating: {df['rating'].max():.2f}")
print(f"Najniższy rating: {df['rating'].min():.2f}")
print(f"Zakres lat: {df['year'].min():.0f} - {df['year'].max():.0f}")
print(f"Liczba reżyserów: {df['director'].nunique()}")
print(f"Liczba unikalnych aktorów: {len(set([actor for actors_list in df['actors'] for actor in actors_list]))}\n")

# Top 10 filmów
print("\nTOP 10 FILMÓW z najwyższą oceną:\n")
print(
    df[['title', 'year', 'rating', 'director']].sort_values('rating', ascending=False).head(10).to_string(index=False))

# Najpopularniejsze tagi
print("\n\nTOP 10 TAGÓW z największą liczbą wystąpień:\n")
all_tags = [tag for tags_list in df['tags'] for tag in tags_list]
tag_counts = pd.Series(all_tags).value_counts().head(10)
print(tag_counts)

# ANALIZA REŻYSERÓW
print("\n\nTOP 15 REŻYSERÓW (min. 10 filmów) z najwyższą średnią oceną filmu:\n")
director_stats = df.groupby('director').agg({
    'rating': ['mean', 'count']
}).round(2)
director_stats.columns = ['Średni rating', 'Liczba filmów']
director_stats = director_stats[director_stats['Liczba filmów'] >= 10].sort_values('Średni rating', ascending=False)
print(director_stats.head(15))

# ANALIZA WSPÓŁPRACY AKTOR-REŻYSER
print("\n\nANALIZA WSPÓŁPRACY AKTOR-REŻYSER")

# Tworzenie par aktor-reżyser
collaborations = []
for idx, row in df.iterrows():
    for actor in row['actors']:
        collaborations.append({
            'director': row['director'],
            'actor': actor,
            'rating': row['rating'],
            'year': row['year'],
            'title': row['title']
        })

collab_df = pd.DataFrame(collaborations)

# Znajdź pary, które współpracowały więcej niż raz
collab_counts = collab_df.groupby(['director', 'actor']).size().reset_index(name='num_collaborations')
frequent_collabs = collab_counts[collab_counts['num_collaborations'] >= 2]

# Statystyki dla częstych współprac
frequent_collab_stats = collab_df.merge(frequent_collabs, on=['director', 'actor'])
collab_ratings = frequent_collab_stats.groupby(['director', 'actor', 'num_collaborations']).agg({
    'rating': 'mean'
}).round(3)
collab_ratings.columns = ['avg_rating']
collab_ratings = collab_ratings.reset_index().sort_values('avg_rating', ascending=False)

print(f"\nZnaleziono {len(frequent_collabs)} par aktor-reżyser, które współpracowały 2+ razy\n")
print("\n\nTOP 15 NAJLEPSZYCH WSPÓŁPRAC (min. 2 filmy) z najwyższą średnią oceną filmu:\n")
print(collab_ratings.head(15).to_string(index=False))

# Statystyki porównawcze
ml_data = []
for idx, row in df.iterrows():
    has_frequent_collab = 0
    for actor in row['actors']:
        collab_check = frequent_collabs[
            (frequent_collabs['director'] == row['director']) &
            (frequent_collabs['actor'] == actor)
            ]
        if len(collab_check) > 0:
            has_frequent_collab = 1
            break

    ml_data.append({
        'has_frequent_collab': has_frequent_collab,
        'rating': row['rating']
    })

ml_df = pd.DataFrame(ml_data)

films_with_collab = ml_df[ml_df['has_frequent_collab'] == 1]
films_without_collab = ml_df[ml_df['has_frequent_collab'] == 0]


print("\n\nSTATYSTYKI PORÓWNAWCZE")
print(f"\nFilmy ze stałymi współpracami: {len(films_with_collab)}")
print(f"  Średni rating: {films_with_collab['rating'].mean():.3f}")

print(f"\nFilmy bez stałych współprac: {len(films_without_collab)}")
print(f"  Średni rating: {films_without_collab['rating'].mean():.3f}")

rating_diff = films_with_collab['rating'].mean() - films_without_collab['rating'].mean()
print(f"\nRÓŻNICA: {rating_diff:+.3f} punktu")


#ANALIZA TAGÓW

print("\n\nANALIZA TAGÓW")

# Rozwin wszystkie tagi
all_tags_detailed = []
for idx, row in df.iterrows():
    for tag in row['tags']:
        all_tags_detailed.append({
            'tag': tag,
            'rating': row['rating'],
            'year': row['year']
        })

tags_df = pd.DataFrame(all_tags_detailed)

# Top gatunki według średniej oceny (min 50 filmów)
genre_stats = tags_df.groupby('tag').agg({
    'rating': ['mean', 'count']
}).round(3)
genre_stats.columns = ['avg_rating', 'count']
genre_stats = genre_stats[genre_stats['count'] >= 50].sort_values('avg_rating', ascending=False)

print("\n\nTOP 15 TAGÓW (min. 50 filmów):\n")
print(genre_stats.head(15))

print("\n\nNAJGORSZE 10 TAGÓW:")
print(genre_stats.tail(10))

# Czy więcej gatunków = lepszy film?
print("\n\nLICZBA GATUNKÓW vs OCENA\n")
tag_count_analysis = df.groupby('num_tags')['rating'].agg(['mean', 'count']).round(3)
tag_count_analysis.columns = ['avg_rating', 'num_movies']
tag_count_analysis = tag_count_analysis[tag_count_analysis['num_movies'] >= 10]
print(tag_count_analysis)

# DEKADY KINA

print("\n\nDEKADY KINA")
decade_analysis = df.groupby('decade').agg({
    'rating': ['mean', 'count']
}).round(3)
decade_analysis.columns = ['avg_rating', 'num_movies']
decade_analysis = decade_analysis.sort_values('avg_rating', ascending=False)

print("\nDEKADY RANKING (według średniej oceny):\n")
print(decade_analysis)

# Najlepsze filmy z każdej dekady
print("\n\nNAJLEPSZY FILM Z KAŻDEJ DEKADY\n")
for decade in sorted(df['decade'].unique()):
    decade_movies = df[df['decade'] == decade].sort_values('rating', ascending=False)
    if len(decade_movies) > 0:
        best = decade_movies.iloc[0]
        print(f"{int(decade)}s: {best['title']} ({best['rating']}) - {best['director']}")


# ANALIZA AKTORÓW

print("\n\nANALIZA AKTORÓW")

# Rozwin wszystkich aktorów
all_actors_detailed = []
for idx, row in df.iterrows():
    for actor in row['actors']:
        all_actors_detailed.append({
            'actor': actor,
            'rating': row['rating'],
            'title': row['title']
        })

actors_df = pd.DataFrame(all_actors_detailed)

# Top aktorzy (min 10 filmów)
actor_stats = actors_df.groupby('actor').agg({
    'rating': ['mean', 'count']
}).round(3)
actor_stats.columns = ['avg_rating', 'num_movies']
actor_stats = actor_stats[actor_stats['num_movies'] >= 10].sort_values('avg_rating', ascending=False)

print("\nTOP 20 AKTORÓW (min. 10 filmów):")
print(actor_stats.head(20))


# KOMBINACJE GATUNKÓW

print("\n\nKOMBINACJE GATUNKÓW")

# Tworzenie par gatunków
genre_pairs = []
for idx, row in df.iterrows():
    tags_list = row['tags']
    if len(tags_list) >= 2:
        tags_sorted = sorted(tags_list)
        for i in range(len(tags_sorted)):
            for j in range(i + 1, len(tags_sorted)):
                genre_pairs.append({
                    'pair': f"{tags_sorted[i]} + {tags_sorted[j]}",
                    'rating': row['rating']
                })

pairs_df = pd.DataFrame(genre_pairs)

# Najlepsze kombinacje (min 20 filmów)
pair_stats = pairs_df.groupby('pair').agg({
    'rating': ['mean', 'count']
}).round(3)
pair_stats.columns = ['avg_rating', 'count']
pair_stats = pair_stats[pair_stats['count'] >= 20].sort_values('avg_rating', ascending=False)

print("\n\nTOP 15 KOMBINACJI GATUNKÓW (min. 20 filmów):\n")
print(pair_stats.head(15))

print("\n\nNAJGORSZE 10 KOMBINACJI:\n")
print(pair_stats.tail(10))

# Najczęstsze kombinacje
print("\n\nNAJCZĘSTSZE KOMBINACJE:\n")
most_common = pair_stats.sort_values('count', ascending=False).head(10)
print(most_common)


# WIZUALIZACJE

fig = plt.figure(figsize=(20, 15))

# 1. Histogram ratingów
plt.subplot(3, 3, 1)
plt.hist(df['rating'], bins=40, edgecolor='black', alpha=0.7, color='lightblue')
plt.axvline(df['rating'].mean(), color='green', linestyle='-', linewidth=2,
            label=f'Średnia ({df["rating"].mean():.2f})')
plt.xlabel('Rating')
plt.ylabel('Liczba filmów')
plt.title('Rozkład ratingów')
plt.legend()

# 2. Rating vs Rok
plt.subplot(3, 3, 2)
plt.scatter(df['year'], df['rating'], alpha=0.5, color='green')
plt.xlabel('Rok')
plt.ylabel('Rating')
plt.title('Rating vs Rok produkcji')

# 3. Top 10 tagów
plt.subplot(3, 3, 3)
plt.barh(range(len(tag_counts)), tag_counts.values, color='coral')
plt.yticks(range(len(tag_counts)), tag_counts.index)
plt.xlabel('Liczba wystąpień')
plt.title('Top 10 najpopularniejszych tagów')

# 4. Top gatunki
plt.subplot(3, 3, 4)
top_genres = genre_stats.head(10).sort_values('avg_rating', ascending=True)
plt.barh(range(len(top_genres)), top_genres['avg_rating'], color='lightgreen', edgecolor='black')
plt.yticks(range(len(top_genres)), top_genres.index)
plt.xlabel('Średni rating')
plt.title('Top 10 tagów według ocen')
plt.xlim(0, 10)

# 5. Liczba gatunków vs rating
plt.subplot(3, 3, 5)
plt.plot(tag_count_analysis.index, tag_count_analysis['avg_rating'], marker='o', linewidth=2)
plt.xlabel('Liczba gatunków')
plt.ylabel('Średni rating')
plt.title('Liczba gatunków vs Rating')
plt.grid(True, alpha=0.3)

# 6. Dekady ranking
plt.subplot(3, 3, 6)
decade_sorted = decade_analysis.sort_values('avg_rating', ascending=True)
colors = plt.cm.viridis(np.linspace(0, 1, len(decade_sorted)))
plt.barh(range(len(decade_sorted)), decade_sorted['avg_rating'], color=colors, edgecolor='black')
plt.yticks(range(len(decade_sorted)), [f"{int(d)}s" for d in decade_sorted.index])
plt.xlabel('Średni rating')
plt.title('Dekady - Ranking jakości')
plt.xlim(0, 10)

# 7. Liczba filmów w dekadach
plt.subplot(3, 3, 7)
decade_count = df.groupby('decade').size().sort_index()
plt.bar(decade_count.index, decade_count.values, color='coral', edgecolor='black', width=8)
plt.xlabel('Dekada')
plt.ylabel('Liczba filmów')
plt.title('Produkcja filmowa w dekadach')
plt.xticks(rotation=45)

# 8. Top aktorzy
plt.subplot(3, 3, 8)
top_actors = actor_stats.head(10).sort_values('avg_rating', ascending=True)
plt.barh(range(len(top_actors)), top_actors['avg_rating'], color='skyblue', edgecolor='black')
plt.yticks(range(len(top_actors)), top_actors.index, fontsize=8)
plt.xlabel('Średni rating')
plt.title('Top 10 aktorów')
plt.xlim(0, 10)

# 9. Współpraca aktor-reżyser
plt.subplot(3, 3, 9)
plt.bar(['Bez współpracy', 'Ze stałą współpracą'],
        [films_without_collab['rating'].mean(), films_with_collab['rating'].mean()],
        color=['lightcoral', 'lightgreen'], edgecolor='black')
plt.ylabel('Średni rating')
plt.title('Wpływ stałej współpracy aktor-reżyser')
plt.ylim(0, 10)
for i, v in enumerate([films_without_collab['rating'].mean(), films_with_collab['rating'].mean()]):
    plt.text(i, v + 0.1, f'{v:.2f}', ha='center', fontweight='bold')

plt.tight_layout()
plt.savefig('analiza_filmow_kompletna.png', dpi=150, bbox_inches='tight')
print("\n\nZapisano wykres: analiza_filmow_kompletna.png")