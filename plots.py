import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import ast

# Konfiguracja stylu
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = '#f8f9fa'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.titleweight'] = 'bold'


df = pd.read_csv("movies_data_clean.csv")
df['tags_list'] = df['tags'].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
df['actors_list'] = df['actors'].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
df['writers_list'] = df['writers'].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)

# KONWERSJA ROKU NA INT
df['year'] = pd.to_numeric(df['year'], errors='coerce')
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')

# Usuń wiersze z brakującymi latami
df = df.dropna(subset=['year'])
df['year'] = df['year'].astype(int)


# WORDCLOUD TAGÓW
text = " ".join([tag for tags in df['tags_list'] for tag in tags])
wordcloud = WordCloud(
    width=1200,
    height=600,
    background_color="white",
    colormap="viridis",
    max_words=100,
    relative_scaling=0.5,
    min_font_size=10
).generate(text)

plt.figure(figsize=(14, 7))
plt.imshow(wordcloud, interpolation="bilinear")
plt.axis("off")
plt.title("Chmura Tagów Filmowych", fontsize=18, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('wordcloud_tags.png', dpi=300, bbox_inches='tight')
plt.show()

# ROZKŁAD RATINGÓW
fig, ax = plt.subplots(figsize=(12, 6))
sns.histplot(df['rating'], bins=30, kde=True, color="#3498db", edgecolor='black', alpha=0.7, ax=ax)
ax.axvline(df['rating'].mean(), color='red', linestyle='--', linewidth=2,
           label=f'Średnia: {df["rating"].mean():.2f}')
ax.set_xlabel('Rating IMDB', fontsize=12)
ax.set_ylabel('Liczba filmów', fontsize=12)
ax.set_title('Rozkład Ocen IMDB', fontsize=16, fontweight='bold', pad=15)
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('rating_distribution.png', dpi=300, bbox_inches='tight')
plt.show()

# TOP 10 TAGÓW
tags_exploded = df.explode('tags_list')
top_tags = tags_exploded['tags_list'].value_counts().head(10)

fig, ax = plt.subplots(figsize=(12, 7))
colors = plt.cm.Set3(range(len(top_tags)))
bars = ax.barh(range(len(top_tags)), top_tags.values, color=colors, edgecolor='black', linewidth=1.5)
ax.set_yticks(range(len(top_tags)))
ax.set_yticklabels(top_tags.index, fontsize=11)
ax.set_xlabel('Liczba wystąpień', fontsize=12)
ax.set_title('Top 10 Najpopularniejszych Tagów', fontsize=16, fontweight='bold', pad=15)
ax.invert_yaxis()
ax.grid(axis='x', alpha=0.3)

#wartości na końcu słupków
for i, (bar, value) in enumerate(zip(bars, top_tags.values)):
    ax.text(value + 50, i, f'{value:,}', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('top_tags.png', dpi=300, bbox_inches='tight')
plt.show()

# TOP 10 REŻYSERÓW
top_directors = df['director'].value_counts().head(10)

fig, ax = plt.subplots(figsize=(12, 7))
colors = plt.cm.tab20(range(len(top_directors)))
bars = ax.barh(range(len(top_directors)), top_directors.values, color=colors,
               edgecolor='black', linewidth=1.5)
ax.set_yticks(range(len(top_directors)))
ax.set_yticklabels(top_directors.index, fontsize=11)
ax.set_xlabel('Liczba filmów', fontsize=12)
ax.set_title('Top 10 Reżyserów z największą ilością filmów', fontsize=16, fontweight='bold', pad=15)
ax.invert_yaxis()
ax.grid(axis='x', alpha=0.3)

# dodaj wartości
for i, (bar, value) in enumerate(zip(bars, top_directors.values)):
    ax.text(value + 0.3, i, f'{value}', va='center', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('top_directors.png', dpi=300, bbox_inches='tight')
plt.show()

# TOP 15 SCENARZYSTÓW
writers_exploded = df.explode('writers_list')
top_writers = writers_exploded['writers_list'].value_counts().head(15)

fig, ax = plt.subplots(figsize=(14, 8))
colors = plt.cm.tab20(range(len(top_writers)))
bars = ax.bar(range(len(top_writers)), top_writers.values, color=colors,
              edgecolor='black', linewidth=1.5, alpha=0.8)
ax.set_xticks(range(len(top_writers)))
ax.set_xticklabels(top_writers.index, rotation=45, ha='right', fontsize=10)
ax.set_ylabel('Liczba filmów', fontsize=12)
ax.set_title('Top 15 Scenarzystów z największą ilością filmów', fontsize=16, fontweight='bold', pad=15)
ax.grid(axis='y', alpha=0.3)

# wartości na słupkach
for i, (bar, value) in enumerate(zip(bars, top_writers.values)):
    ax.text(i, value + 1, f'{value}', ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('top_writers.png', dpi=300, bbox_inches='tight')
plt.show()

# TOP 15 AKTORÓW
actors_exploded = df.explode('actors_list')
top_actors = actors_exploded['actors_list'].value_counts().head(15)

fig, ax = plt.subplots(figsize=(14, 8))
colors = plt.cm.tab20b(range(len(top_actors)))
bars = ax.bar(range(len(top_actors)), top_actors.values, color=colors,
              edgecolor='black', linewidth=1.5, alpha=0.8)
ax.set_xticks(range(len(top_actors)))
ax.set_xticklabels(top_actors.index, rotation=45, ha='right', fontsize=10)
ax.set_ylabel('Liczba filmów', fontsize=12)
ax.set_title('Top 15 Aktorów z największą ilością filmów', fontsize=16, fontweight='bold', pad=15)
ax.grid(axis='y', alpha=0.3)

# dodaj wartości
for i, (bar, value) in enumerate(zip(bars, top_actors.values)):
    ax.text(i, value + 1, f'{value}', ha='center', va='bottom', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.savefig('top_actors.png', dpi=300, bbox_inches='tight')
plt.show()

# LICZBA FILMÓW W CZASIE
movies_per_year = df['year'].value_counts().sort_index()

fig, ax = plt.subplots(figsize=(14, 7))
ax.plot(movies_per_year.index, movies_per_year.values, marker='o', linewidth=2.5,
        markersize=6, color='pink', markerfacecolor='white', markeredgewidth=2)
ax.set_xlabel('Rok', fontsize=12)
ax.set_ylabel('Liczba filmów', fontsize=12)
ax.set_title('Produkcja Filmowa w Czasie', fontsize=16, fontweight='bold', pad=15)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('movies_over_time.png', dpi=300, bbox_inches='tight')
plt.show()

# LICZBA FILMÓW W CZASIE DO 2020
df_2020 = df[df['year'] <= 2020]
movies_per_year_2020 = df_2020['year'].value_counts().sort_index()

fig, ax = plt.subplots(figsize=(14, 7))
ax.plot(movies_per_year_2020.index, movies_per_year_2020.values, marker='o', linewidth=2.5,
        markersize=6, color='purple', markerfacecolor='white', markeredgewidth=2)
ax.set_xlabel('Rok', fontsize=12)
ax.set_ylabel('Liczba filmów', fontsize=12)
ax.set_title('Produkcja Filmowa w Czasie (do 2020)', fontsize=16, fontweight='bold', pad=15)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('movies_over_time_2020.png', dpi=300, bbox_inches='tight')
plt.show()

# ŚREDNI RATING W CZASIE
avg_rating = df.groupby("year")["rating"].mean().reset_index()
avg_rating = avg_rating.sort_values("year")

plt.figure(figsize=(12, 6))
sns.lineplot(x="year", y="rating", data=avg_rating, marker="o")
plt.title("Średnia ocena na przestrzeni lat")
plt.xlabel('Rok')
plt.ylabel('Rating')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('avg_rating_over_time.png', dpi=300, bbox_inches='tight')
plt.show()