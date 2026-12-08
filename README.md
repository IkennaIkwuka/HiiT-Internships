# HiiT-Internships

Coursework from a HiiT Python training program, from early exercises to a final project.

## Contents

- `python/main_calculator.py` and `python/calculator_operations.py`: a calculator, with the arithmetic kept in its own module.
- `python/oop_class/`: object-oriented programming exercises.
- `python/module_final_project/`: the final project, a Hacker News scraper. My project report is in the same folder as a PDF.
- `hackathon_hiit/hiit.py`: hackathon submission (PayLink, an offline fintech demo scaffold using React and Tailwind from a CDN).

## Running the scraper

The scraper reads the first three pages of Hacker News and saves each story's title, link, points, author, comment count and rank to a SQLite file. Stories already saved are skipped.

You need Python 3.10 or newer. Run these from the top folder of the repository, since the database path is relative to it.

```
pip install requests beautifulsoup4 schedule
python python/module_final_project/database.py
python python/module_final_project/scraper.py
```

The first line installs the three libraries and the second creates the database. The third starts the scraper, which runs every five minutes until you stop it with Ctrl+C, so expect the first results after five minutes.

To see how many stories are stored:

```
python python/module_final_project/checker_test.py
```
