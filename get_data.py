import csv
import time
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

PATH = "C:/Program Files (x86)/chromedriver-win64/chromedriver-win64/chromedriver.exe"

#  opcje Chrome
options = Options()
options.add_argument("--lang=en-US")
options.add_experimental_option('prefs', {'intl.accept_languages': 'en,en_US'})

service = Service(PATH)
driver = webdriver.Chrome(service=service, options=options)


def get_movie_data(url):
    #  ?language=en-US do URL
    if "?" in url:
        url = url + "&language=en-US"
    else:
        url = url + "?language=en-US"

    driver.get(url)


    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CLASS_NAME, "ipc-metadata-list-item__label"))
        )
    except:
        pass

    time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "html.parser")

    # tytul
    title_elem = soup.find("span", {"class": "hero__primary-text"})
    title = title_elem.text.strip() if title_elem else None

    # rok
    year = None
    try:
        year_elem = soup.select_one("ul.ipc-inline-list li a[href*='releaseinfo']")
        if year_elem:
            year = year_elem.text.strip()
    except:
        year = None

    # ocena
    rating_elem = soup.find("span", {"class": "sc-4dc495c1-1"})
    rating = rating_elem.text.strip() if rating_elem else None

    # rezyser
    director = None
    director_section = soup.find("li", {"data-testid": "title-pc-principal-credit"})
    if director_section:
        label = director_section.find("span", class_="ipc-metadata-list-item__label")
        if label and "Director" in label.text:
            director_link = director_section.find("a", {"class": "ipc-metadata-list-item__list-content-item"})
            director = director_link.text.strip() if director_link else None

    # scenarzysci
    writers = []
    all_sections = soup.find_all("li", class_="ipc-metadata-list__item")

    for section in all_sections:
        label = section.find("span", class_="ipc-metadata-list-item__label")
        if label:
            label_text = label.text.strip()

            if "Writer" in label_text or "writer" in label_text:
                # Metoda 1: Linki <a>
                writer_links = section.find_all("a", class_="ipc-metadata-list-item__list-content-item")
                if writer_links:
                    writers = [w.text.strip() for w in writer_links]
                else:
                    # Metoda 2: Tekst z diva
                    list_div = section.find("div", class_="ipc-metadata-list-item__content-container")
                    if list_div:
                        full_text = list_div.get_text(separator=" | ", strip=True)
                        if "•" in full_text:
                            writers = [w.strip() for w in full_text.split("•")]
                        elif "|" in full_text:
                            writers = [w.strip() for w in full_text.split("|")]
                        else:
                            writers = [full_text]
                break

    # Jeśli nie znaleziono scenarzystów, użyj reżysera
    if not writers and director:
        writers = [director]

    # aktorzy
    actors = []
    actor_links = soup.find_all("a", {"class": "ipc-metadata-list-item__list-content-item"})
    for a in actor_links[1:]:
        name = a.text.strip()
        if name and name != director and name not in writers:
            actors.append(name)
            if len(actors) >= 6:
                break

    # tagi
    tags = []
    tag_elems = soup.select("span.ipc-chip__text")
    if tag_elems:
        tags = [t.text.strip() for t in tag_elems]

    return {
        "title": title,
        "year": year,
        "rating": rating,
        "director": director,
        "writers": writers,
        "actors": actors,
        "tags": tags,
    }



movie_links = []
with open("links.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        if row:
            url = row[0].strip()
            if url.startswith("http"):
                movie_links.append(url)

movies_data = []
for i, url in enumerate(movie_links, 1):
    print(f"Pobieram film {i}/{len(movie_links)}")
    try:
        info = get_movie_data(url)
        movies_data.append(info)
    except Exception as e:
        print(f"  BŁĄD: {e}")

    time.sleep(1)

with open("movies_data.csv", "w", newline="", encoding="utf-8") as f:
    fieldnames = ["title", "year", "rating", "director", "writers", "actors", "tags"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(movies_data)

print(f"\n Zapisano {len(movies_data)} filmów do movies_data.csv")

driver.quit()