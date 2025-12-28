import pandas as pd
import ast
import re

input_file = "movies_data.csv"
output_file = "movies_data_clean.csv"

df = pd.read_csv(input_file)

# Usunięcie wierszy bez ratingu
df = df.dropna(subset=["rating"])

# Wzorce do wykrywania śmieci w aktorach
date_pattern = re.compile(
    r"\b(\d{1,2}|\d{4})\b|January|February|March|April|May|June|July|August|September|October|November|December",
    re.IGNORECASE
)

country_pattern = re.compile(
    r"United States|USA|UK|France|Germany|Italy|Spain|Canada|Australia",
    re.IGNORECASE
)

#Funkcja czyszcząca listy
def clean_list(value, remove_value=None, clean_actors=False):
    if pd.isna(value):
        return value
    try:
        lst = ast.literal_eval(value)
        if not isinstance(lst, list):
            return value

        cleaned = []
        for item in lst:
            if not isinstance(item, str):
                continue

            # Usuwanie dat i krajów z aktorów
            if clean_actors:
                if date_pattern.search(item):
                    continue
                if country_pattern.fullmatch(item.strip()):
                    continue

            cleaned.append(item)

        # usunięcie duplikatów
        cleaned = list(dict.fromkeys(cleaned))

        # usunięcie konkretnej wartości
        if remove_value:
            cleaned = [x for x in cleaned if x != remove_value]

        return str(cleaned)

    except Exception:
        return value

# Czyszczenie aktorów
df["actors"] = df["actors"].apply(lambda x: clean_list(x, clean_actors=True))

# Czyszczenie tagów
df["tags"] = df["tags"].apply(lambda x: clean_list(x, remove_value="Back to top"))

df.to_csv(output_file, index=False)

print(f"Zapisano dane do: {output_file}")
