"""Download the competition catalog and fill categories/competitions tables."""

from sqlalchemy import func, select

from tennis_analytics.api.client import get_json
from tennis_analytics.database.models import Category, Competition
from tennis_analytics.database.session import make_session_factory


def collect_competitions() -> tuple[int, int]:
    """Fetch one official feed and upsert its category and competition records."""
    payload = get_json("competitions")
    competitions = payload.get("competitions")
    if not isinstance(competitions, list):
        raise RuntimeError("The competitions feed did not contain a competitions list.")

    categories_by_id = {}
    valid_competitions = []
    for item in competitions:
        if not isinstance(item, dict) or not item.get("id") or not item.get("name"):
            continue
        category = item.get("category")
        if isinstance(category, dict) and category.get("id") and category.get("name"):
            category_id = category["id"]
            categories_by_id[category_id] = {
                "id": category_id,
                "name": category["name"],
                "country_code": category.get("country_code"),
            }
        valid_competitions.append(item)

    Session = make_session_factory()
    with Session.begin() as session:
        for row in categories_by_id.values():
            session.merge(Category(**row))
        session.flush()
        for item in valid_competitions:
            category = item.get("category")
            category_id = category.get("id") if isinstance(category, dict) else None
            if category_id not in categories_by_id:
                category_id = None
            session.merge(
                Competition(
                    id=item["id"],
                    name=item["name"],
                    category_id=category_id,
                    parent_id=item.get("parent_id"),
                    competition_type=item.get("type"),
                    gender=item.get("gender"),
                    level=item.get("level"),
                )
            )
        category_count = session.scalar(select(func.count()).select_from(Category)) or 0
        competition_count = session.scalar(select(func.count()).select_from(Competition)) or 0

    return category_count, competition_count


def main() -> None:
    categories, competitions = collect_competitions()
    print("SportRadar Tennis catalog saved to data/tennis_analytics.db")
    print(f"Categories saved: {categories}")
    print(f"Competitions saved: {competitions}")


if __name__ == "__main__":
    main()