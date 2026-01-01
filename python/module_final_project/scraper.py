import sqlite3
import time

import requests
import schedule
from bs4 import BeautifulSoup, Tag


def fetch_page(page_number):
    url = f"https://news.ycombinator.com/news?p={page_number}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching page {page_number}: {e}")
        return


def extract_story_id(story: Tag) -> int | None:
    story_id_raw = story.get("id")
    if isinstance(story_id_raw, str) and story_id_raw.isdigit():
        return int(story_id_raw)
    else:
        return


def extract_rank(story) -> int | None:
    rank_tag = story.find("span", class_="rank")
    if not rank_tag:
        return

    rank_text = rank_tag.get_text(strip=True).replace(".", "")
    return int(rank_text) if rank_text.isdigit() else 0


def extract_title_and_url(story) -> tuple[str, str] | None:
    titleline = story.find("span", class_="titleline")
    if not titleline:
        return

    title_tag = titleline.find("a")
    if not title_tag:
        return

    return (
        title_tag.get_text(strip=True),
        title_tag.get("href"),
    )


def extract_subtext(story):
    subtext_row = story.find_next_sibling("tr")
    if not subtext_row:
        return
    return subtext_row.find("td", class_="subtext")


def extract_points(subtext) -> int:
    points_tag = subtext.find("span", class_="score")
    if not points_tag:
        return 0

    points_text = points_tag.get_text(strip=True).replace(" points", "")
    return int(points_text) if points_text.isdigit() else 0


def extract_author(subtext):
    author_tag = subtext.find("a", class_="hnuser")
    return author_tag.get_text(strip=True) if author_tag else None


def extract_comments(subtext) -> int:
    links = subtext.find_all("a")
    if not links:
        return 0

    first_word = links[-1].get_text(strip=True).split()[0]
    return int(first_word) if first_word.isdigit() else 0


def parse_page(html: str):
    soup = BeautifulSoup(html, "html.parser")
    records = []

    # This line selects all table rows that represent
    # individual Hacker News stories and stores them in a list.
    # It uses BeautifulSoup to locate all HTML table rows with the class athing,
    # which correspond to individual stories on the Hacker News website.
    stories = soup.find_all("tr", class_="athing")

    for story in stories:
        try:
            story_id = extract_story_id(story)  # Extracts the unique ID of each story
            rank = extract_rank(story)  # Extracts the rank of each story on the page
            title_url = extract_title_and_url(
                story
            )  # Extracts the title and URL of each story
            subtext = extract_subtext(
                story
            )  # Extracts the subtext row containing points, author, and comments

            if not all([story_id, rank is not None, title_url, subtext]):
                continue
            title, url = title_url if title_url else (None, None)
            record = {
                "story_id": story_id,
                "title": title,
                "url": url,
                "points": extract_points(subtext),
                "author": extract_author(subtext),
                "comments": extract_comments(subtext),
                "rank": rank,
            }
            records.append(record)
        except Exception as e:
            print(f"Error parsing story: {e}")
    return records


def save_to_db(records) -> None:
    if not records:
        return

    conn = sqlite3.connect("python/module_final_project/hackernews.db")
    cursor = conn.cursor()

    cursor.executemany(
        """
        INSERT OR IGNORE INTO hacker_news_stories (
            story_id,
            title,
            url,
            points,
            author,
            comments,
            rank
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        [
            (
                record["story_id"],
                record["title"],
                record["url"],
                record["points"],
                record["author"],
                record["comments"],
                record["rank"],
            )
            for record in records
        ],
    )
    # Commit changes and close connection
    conn.commit()
    conn.close()


def run_scraper():
    all_records = []

    for page_number in range(1, 4):
        html = fetch_page(page_number)

        if not html:
            continue

        records = parse_page(html)
        all_records.extend(records)

    save_to_db(all_records)
    print(f"Scraping completed. {len(all_records)} records processed.")


def schedule_scraper():
    schedule.every(5).minutes.do(run_scraper)
    print("Scheduler started. Scraper will run every 5 minutes.")

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    schedule_scraper()
