from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import csv

PATH = "C:/Program Files (x86)/chromedriver-win64/chromedriver-win64/chromedriver.exe"

service = Service(PATH)
driver = webdriver.Chrome(service=service)

#pobieranie linkow do strony z ktroej chce dane

all_movie_links = []

def get_imdb_links(url, title_selector, source_name):
    print(f"Pobieranie linków z: {source_name}...")
    driver.get(url)

#musi to byc bo inaczej nie laduje calej strony i daje mniej wynikow
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height

    soup = BeautifulSoup(driver.page_source, "html.parser")
    links = soup.select(title_selector)

    added = 0
    for link in links:
        href = link.get("href")
        if href and href.startswith("/title/"):
            full_url = "https://www.imdb.com" + href.split("?")[0]
            if full_url not in all_movie_links:
                all_movie_links.append(full_url)
                added += 1

    print(f"  Dodano {added} nowych linków z {source_name} (łącznie: {len(all_movie_links)})")

get_imdb_links(
    url="https://www.imdb.com/chart/top/",
    title_selector="li.ipc-metadata-list-summary-item a.ipc-title-link-wrapper[href^='/title/']",
    source_name="IMDb Top 250"
)

get_imdb_links(
    url="https://www.imdb.com/chart/moviemeter/",
    title_selector="li.ipc-metadata-list-summary-item a.ipc-title-link-wrapper[href^='/title/']",
    source_name="Most Popular (MovieMeter)"
)


def scroll_slow():
    """Przewija stronę powoli, żeby IMDb wyrenderował dynamiczne elementy"""
    for y in range(0, 5000, 500):
        driver.execute_script(f"window.scrollTo(0, {y});")
        time.sleep(0.3)


def find_load_more_button():
    """Szukamy na 4 sposoby, bo IMDb często zmienia strukturę"""
    selectors = [
        "//button[contains(text(),'50 more')]",
        "//span[contains(text(),'50 more')]/ancestor::button",
        "//button[contains(@class,'ipc-see-more')]",
        "//button[contains(@class,'ipc-load-more')]"
    ]

    for xp in selectors:
        try:
            btn = WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((By.XPATH, xp))
            )
            return btn
        except:
            pass

    return None


def get_advanced_links_loadmore(url, title_selector, clicks, source_name):

    driver.get(url)
    print(f"\nPobieranie z: {source_name} (max {clicks} kliknięć)\n")
    time.sleep(3)

    for i in range(clicks):

        scroll_slow()  # ← KLUCZOWE !!!
        time.sleep(1)

        soup = BeautifulSoup(driver.page_source, "html.parser")
        links = soup.select(title_selector)

        print(f"Kliknięcie {i+1}: wykryto {len(links)} elementów")

        added = 0
        for link in links:
            href = link.get("href")
            if href and "/title/tt" in href:
                title_id = href.split("/title/")[1].split("?")[0].split("/")[0]
                full_url = f"https://www.imdb.com/title/{title_id}/"
                if full_url not in all_movie_links:
                    all_movie_links.append(full_url)
                    added += 1

        print(f"  Dodano: {added} nowych — razem: {len(all_movie_links)}")

        btn = find_load_more_button()

        if not btn:
            print("Brak przycisku '50 more' — KONIEC\n")
            break

        print("  Klikam przycisk '50 more'...")
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(3)

get_advanced_links_loadmore(
    url="https://www.imdb.com/search/title/?title_type=feature,tv_movie,tv_special,video",
    title_selector="a.ipc-title-link-wrapper",
    clicks=100,
    source_name="IMDb Advanced Search (Load More)"
)


print(f"\nŁĄCZNIE UNIKALNYCH LINKÓW: {len(all_movie_links)}")

with open("links.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Link"])
    for link in all_movie_links:
        writer.writerow([link])

print("Zapisano linki do pliku links.csv\n")


driver.quit()