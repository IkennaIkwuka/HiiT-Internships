import sqlite3


def create_database():
    # Connect to SQLite database (creates file if it doesn't exist)
    conn = sqlite3.connect("python/module_final_project/hackernews.db")
    cursor = conn.cursor()

    # Creates table
    # story_id is unique to prevent duplicate entries
    # scraped_at records the timestamp of when the record was added
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hacker_news_stories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            story_id INTEGER UNIQUE,
            title TEXT NOT NULL,
            url TEXT,
            points INTEGER,
            author TEXT,
            comments INTEGER,
            rank INTEGER,
            scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Commit changes and close connection
    conn.commit()
    conn.close()
    print("Database and table created successfully.")


if __name__ == "__main__":
    create_database()
