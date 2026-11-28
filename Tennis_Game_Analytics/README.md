# Tennis Game Analytics

A Python and Streamlit project for exploring tennis data from SportRadar. It is separate from the completed Cricbuzz project.

## Current stage

The six tables are `categories`, `competitions`, `complexes`, `venues`, `competitor_rankings`, and `competitors`. The competitions feed fills categories and competitions; the complexes feed fills complexes and venues; the doubles rankings feed fills competitor rankings and the basic competitor details included in those ranking rows.

## Project structure

- `app.py` - interactive dashboard with player search, ranking details, competition and venue analysis, and country comparisons
- `src/tennis_analytics/api/` - authenticated SportRadar request helper
- `src/tennis_analytics/collectors/competitions.py` - downloads competitions and extracts categories
- `src/tennis_analytics/collectors/complexes.py` - downloads complexes and venues
- `src/tennis_analytics/collectors/rankings.py` - downloads doubles rankings and competitor details
- `src/tennis_analytics/database/` - SQLAlchemy table definitions and SQLite setup
- `data/tennis_analytics.db` - local database created by collectors
- `sql/analytics_queries.sql` - 20 documented SQL analysis queries for the three data groups
- `tests/` - automated checks
- `docs/` - project notes

## Keep the API key private

The key belongs in `.env` at the project root. `.env.example` is a blank template. The `.env` file is ignored by Git. Do not put the real key in source code, screenshots, or chat.

## Run a collector

Open PowerShell in the project folder. Use the matching command:

### Categories and competitions

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
.\.venv\Scripts\python.exe -m tennis_analytics.collectors.competitions
```

### Complexes and venues

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
.\.venv\Scripts\python.exe -m tennis_analytics.collectors.complexes
```

### Doubles rankings and competitors

```powershell
$env:PYTHONPATH = (Resolve-Path .\src).Path
.\.venv\Scripts\python.exe -m tennis_analytics.collectors.rankings
```

Each collector makes one request and saves its records to `data/tennis_analytics.db`.

## Run the dashboard

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

## Explore the dashboard

- **Player Explorer**: search by player or country, filter ATP/WTA rankings, and inspect a competitor's ranking snapshot.
- **Competition Insights**: compare competition counts across categories.
- **Venue Insights**: compare venue counts across countries.
- **Country Analysis**: compare ranked competitors with listed tennis venues by country.

The dashboard reads the local database and does not call the API while you browse. The country view describes the collected doubles-ranking snapshot; it is not a match-win or player-performance prediction.

## SQL analysis

Open `sql/analytics_queries.sql` in a SQLite editor such as DB Browser for SQLite. It contains 20 labeled queries covering categories and competitions, complexes and venues, and doubles rankings and competitors. These queries were run against the current local database.
