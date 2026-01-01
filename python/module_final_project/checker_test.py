import sqlite3

conn = sqlite3.connect("python/module_final_project/hackernews.db")
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM hacker_news_stories")
print(cursor.fetchone())

conn.close()
