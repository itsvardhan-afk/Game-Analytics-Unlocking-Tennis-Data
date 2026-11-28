"""Download doubles rankings and save ranked competitor information."""

from sqlalchemy import func, select

from tennis_analytics.api.client import get_json
from tennis_analytics.database.models import Competitor, CompetitorRanking
from tennis_analytics.database.session import make_session_factory


def _as_int(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def collect_rankings() -> tuple[int, int]:
    """Fetch the doubles rankings feed and upsert its rows."""
    payload = get_json("double_competitors_rankings")
    rankings = payload.get("rankings")
    if not isinstance(rankings, list):
        raise RuntimeError("The doubles rankings feed did not contain a rankings list.")

    competitors_by_id = {}
    ranking_rows = []
    for ranking in rankings:
        if not isinstance(ranking, dict):
            continue

        ranking_name = ranking.get("name")
        year = _as_int(ranking.get("year"))
        week = _as_int(ranking.get("week"))
        type_id = _as_int(ranking.get("type_id"))
        rows = ranking.get("competitor_rankings", [])
        if not isinstance(rows, list):
            continue

        for row in rows:
            if not isinstance(row, dict):
                continue
            competitor = row.get("competitor")
            if not isinstance(competitor, dict):
                continue

            competitor_id = competitor.get("id")
            name = competitor.get("name")
            if not competitor_id or not name:
                continue

            competitors_by_id[competitor_id] = {
                "id": competitor_id,
                "name": name,
                "country": competitor.get("country"),
                "country_code": competitor.get("country_code"),
                "abbreviation": competitor.get("abbreviation"),
                "gender": ranking.get("gender"),
            }
            if ranking_name is None or year is None or week is None or type_id is None:
                continue

            ranking_rows.append({
                "competitor_id": competitor_id,
                "ranking_name": ranking_name,
                "type_id": type_id,
                "year": year,
                "week": week,
                "gender": ranking.get("gender"),
                "rank": _as_int(row.get("rank")),
                "movement": _as_int(row.get("movement")),
                "points": _as_int(row.get("points")),
                "competitions_played": _as_int(row.get("competitions_played")),
            })

    Session = make_session_factory()
    with Session.begin() as session:
        for row in competitors_by_id.values():
            session.merge(Competitor(**row))
        session.flush()
        for row in ranking_rows:
            session.merge(CompetitorRanking(**row))
        competitor_count = session.scalar(select(func.count()).select_from(Competitor)) or 0
        ranking_count = session.scalar(select(func.count()).select_from(CompetitorRanking)) or 0

    return ranking_count, competitor_count


def main() -> None:
    rankings, competitors = collect_rankings()
    print("SportRadar doubles rankings saved to data/tennis_analytics.db")
    print(f"Ranking rows saved: {rankings}")
    print(f"Competitors saved: {competitors}")


if __name__ == "__main__":
    main()