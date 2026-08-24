import requests
from bs4 import BeautifulSoup
from datetime import datetime
import re

URL = 'https://habr.com/ru/articles/'


KEYWORDS = ['дизайн', 'фото', 'web', 'python']


HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}


def main():
    print(f"Начинаем загрузку страницы: {URL}")

    try:
        response = requests.get(URL, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при загрузке страницы: {e}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')


    articles = soup.find_all('article')
    print(f"Найдено потенциальных карточек статей: {len(articles)}")

    found_count = 0

    for article in articles:

        title_tag = article.find(['h2', 'h3'], class_=lambda c: c and ('title' in c.lower() or 'tm-' in c.lower()))

        if not title_tag:

            title_tag = article.find('h2') or article.find('h3')
            if not title_tag:
                continue

        title = title_tag.get_text(strip=True)
        if not title:
            continue

        link_tag = title_tag.find('a')
        if not link_tag or not link_tag.has_attr('href'):
            continue

        link = link_tag['href']

        if link.startswith('/'):
            link = 'https://habr.com' + link


        date_str = "Дата неизвестна"
        time_tag = article.find('time')
        if time_tag and time_tag.has_attr('datetime'):
            raw_date = time_tag['datetime']
            try:

                date_obj = datetime.fromisoformat(raw_date.replace('Z', '+00:00'))
                date_str = date_obj.strftime('%d.%m.%Y')
            except ValueError:
                date_str = raw_date
        else:

            meta_text = article.get_text()
            match = re.search(r'\b(\d{2})\.(\d{2})\.(\d{4})\b', meta_text)
            if match:
                date_str = f"{match.group(1)}.{match.group(2)}.{match.group(3)}"


        preview_text = ""

        text_tag = article.find('div', class_=lambda c: c and (
                    'body' in c.lower() or 'text' in c.lower() or 'snippet' in c.lower()))
        if text_tag:
            preview_text = text_tag.get_text(strip=True)

        full_text_to_check = (title + " " + preview_text).lower()

        is_match = any(kw.lower() in full_text_to_check for kw in KEYWORDS)

        if is_match:
            print(f"[{date_str}] {title}")
            print(f"Ссылка: {link}")
            print("-" * 50)
            found_count += 1

    if found_count == 0:
        print("\nПодходящих статей не найдено. Возможно, нужно расширить список ключевых слов.")
    else:
        print(f"\nГотово! Найдено подходящих статей: {found_count}")


if __name__ == '__main__':
    main()
