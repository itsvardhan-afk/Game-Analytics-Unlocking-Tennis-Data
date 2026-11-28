"""Download complexes and venues from the SportRadar Tennis API."""

from sqlalchemy import func, select

from tennis_analytics.api.client import get_json
from tennis_analytics.database.models import Complex, Venue
from tennis_analytics.database.session import make_session_factory


def _as_int(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _as_bool(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes"}:
            return True
        if normalized in {"false", "0", "no"}:
            return False
    return None


def collect_complexes() -> tuple[int, int]:
    """Fetch the complexes feed and upsert complexes plus their venues."""
    payload = get_json("complexes")
    complexes = payload.get("complexes")
    if not isinstance(complexes, list):
        raise RuntimeError("The complexes feed did not contain a complexes list.")

    valid_complexes = []
    venues_by_id = {}
    for item in complexes:
        if not isinstance(item, dict) or not item.get("id") or not item.get("name"):
            continue
        valid_complexes.append(item)
        venues = item.get("venues", [])
        if not isinstance(venues, list):
            continue
        for venue in venues:
            if not isinstance(venue, dict) or not venue.get("id") or not venue.get("name"):
                continue
            venues_by_id[venue["id"]] = {
                "id": venue["id"],
                "complex_id": item["id"],
                "name": venue["name"],
                "capacity": _as_int(venue.get("capacity")),
                "changed": _as_bool(venue.get("changed")),
                "city_id": venue.get("city_id"),
                "city_name": venue.get("city_name"),
                "country_code": venue.get("country_code"),
                "country_name": venue.get("country_name"),
                "map_coordinates": venue.get("map_coordinates"),
                "reduced_capacity": _as_bool(venue.get("reduced_capacity")),
                "reduced_capacity_max": _as_int(venue.get("reduced_capacity_max")),
                "timezone": venue.get("timezone"),
            }

    Session = make_session_factory()
    with Session.begin() as session:
        for item in valid_complexes:
            session.merge(Complex(id=item["id"], name=item["name"]))
        session.flush()
        for row in venues_by_id.values():
            session.merge(Venue(**row))
        complex_count = session.scalar(select(func.count()).select_from(Complex)) or 0
        venue_count = session.scalar(select(func.count()).select_from(Venue)) or 0

    return complex_count, venue_count


def main() -> None:
    complexes, venues = collect_complexes()
    print("SportRadar complexes and venues saved to data/tennis_analytics.db")
    print(f"Complexes saved: {complexes}")
    print(f"Venues saved: {venues}")


if __name__ == "__main__":
    main()