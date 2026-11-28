"""Streamlit dashboard for the locally collected SportRadar Tennis data."""

import html
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import create_engine, text
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATABASE_URL = f"sqlite:///{(PROJECT_ROOT / 'data' / 'tennis_analytics.db').as_posix()}"

st.set_page_config(page_title="Tennis Game Analytics", page_icon="🎾", layout="wide")
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    .stApp { background: #02020e; font-family: Inter, system-ui, sans-serif; }
    .stApp::before {
        content: ''; position: fixed; inset: 0; z-index: 0; pointer-events: none;
        opacity: .62;
        background-image:
          radial-gradient(circle, rgba(153,190,255,.9) 0 1px, transparent 1.8px),
          radial-gradient(circle, rgba(112,119,255,.75) 0 1.2px, transparent 2px),
          radial-gradient(ellipse at 50% 0%, rgba(67,70,255,.16), transparent 55%);
        background-size: 137px 137px, 211px 211px, 100% 100%;
        background-position: 19px 14px, 83px 65px, center;
        animation: star-drift 30s linear infinite;
    }
    .stApp::after {
        content: ''; position: fixed; z-index: 0; pointer-events: none;
        left: -20%; right: -20%; bottom: -37%; height: 55%;
        transform: perspective(510px) rotateX(65deg); transform-origin: center top;
        background:
          repeating-linear-gradient(90deg, rgba(94,103,255,.16) 0 1px, transparent 1px 74px),
          repeating-linear-gradient(180deg, rgba(94,103,255,.16) 0 1px, transparent 1px 54px);
        mask-image: linear-gradient(to bottom, #000, transparent 90%);
        animation: grid-drift 9s linear infinite;
    }
    [data-testid="stAppViewContainer"] { position: relative; z-index: 1; background: transparent; }
    .block-container { position: relative; z-index: 2; padding-top: 2rem; padding-bottom: 3rem; }
    [data-testid="stMetric"] {
        position: relative; overflow: hidden; isolation: isolate;
        background: linear-gradient(145deg, rgba(25,25,53,.94), rgba(9,9,25,.98)) padding-box,
                    linear-gradient(130deg, rgba(103,111,255,.65), rgba(118,128,255,.12), rgba(103,111,255,.35)) border-box;
        border: 1px solid transparent; border-radius: 16px; padding: 1rem 1.15rem;
        box-shadow: 0 18px 46px rgba(0,0,18,.34), 0 0 22px rgba(76,82,255,.08);
        transition: transform 250ms ease, box-shadow 250ms ease;
    }
    [data-testid="stMetric"]:hover { transform: translateY(-3px); box-shadow: 0 22px 54px rgba(0,0,22,.48), 0 0 28px rgba(76,82,255,.18); }
    [data-testid="stMetric"]::after {
        content: ''; position: absolute; z-index: -1; width: 170px; height: 120px; right: -60px; top: -70px;
        background: rgba(93,99,255,.17); filter: blur(35px); border-radius: 50%;
    }
    [data-testid="stMetricLabel"] { color: rgba(208,210,236,.66); }
    [data-testid="stMetricValue"] { color: #eef0ff; }
    button[data-baseweb="tab"] { background: rgba(15,15,36,.82); border-radius: 9px 9px 0 0; }
    button[data-baseweb="tab"][aria-selected="true"] { background: rgba(83,88,255,.2); color: #c4c7ff; }
    [data-testid="stButton"] button {
        border: 1px solid rgba(118,128,255,.3); border-radius: 10px;
        background: linear-gradient(110deg, rgba(49,51,106,.48), rgba(28,28,61,.65));
    }
    [role="dialog"] {
        border: 1px solid rgba(118,128,255,.34) !important;
        border-radius: 20px !important;
        background: linear-gradient(145deg, rgba(20,20,48,.99), rgba(7,7,22,.99)) !important;
        box-shadow: 0 28px 90px rgba(0,0,20,.66), 0 0 36px rgba(76,82,255,.14) !important;
    }
    div[data-testid="stMarkdown"] table { border-collapse: collapse; width: 100%; background: rgba(9,9,25,.72); }
    div[data-testid="stMarkdown"] th { background: rgba(68,73,190,.34); color: #d7d9ff; text-align: left; }
    div[data-testid="stMarkdown"] td, div[data-testid="stMarkdown"] th {
        border-bottom: 1px solid rgba(118,128,255,.15); padding: 0.55rem 0.7rem;
    }
    div[data-testid="stMarkdown"] tr:hover td { background: rgba(76,82,255,.1); }
    .hero-panel {
        position: relative; overflow: hidden;
        background: linear-gradient(110deg, rgba(20,20,53,.96), rgba(10,10,29,.9));
        border: 1px solid rgba(118,128,255,.3); border-radius: 20px; padding: 1.5rem 1.8rem;
        margin-bottom: 1.4rem;
        box-shadow: 0 28px 70px rgba(0,0,18,.42), inset 0 1px rgba(255,255,255,.04);
    }
    .hero-kicker { color: #9ca2ff; text-transform: uppercase; letter-spacing: .16em;
        font-size: .76rem; font-weight: 700; }
    .hero-title { color: #f0f1ff; font-size: 2.3rem; font-weight: 800; margin: .35rem 0; }
    .hero-copy { color: rgba(208,210,236,.72); margin: 0; }
    @keyframes star-drift { to { background-position: 156px 151px, -128px 276px, center; } }
    @keyframes grid-drift { to { background-position: 74px 0, 0 54px; } }
    @media (prefers-reduced-motion: reduce) {
        .stApp::before, .stApp::after { animation: none !important; }
        [data-testid="stMetric"] { transition: none !important; }
    }
    @media (max-width: 700px) { .hero-title { font-size: 1.7rem; } }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_engine():
    return create_engine(DATABASE_URL)


@st.cache_data(ttl=60)
def read_data(sql: str) -> list[dict]:
    with get_engine().connect() as connection:
        return [dict(row) for row in connection.execute(text(sql)).mappings().all()]


def show_table(data: list[dict], max_rows: int | None = None) -> None:
    """Render query results as HTML without importing pandas or pyarrow."""
    visible = data if max_rows is None else data[:max_rows]
    if not visible:
        st.caption("No rows match these filters.")
        return
    columns = list(visible[0])
    header = "".join(f"<th>{html.escape(str(column.replace('_', ' ').title()))}</th>" for column in columns)
    body = "".join(
        "<tr>" + "".join(
            f"<td>{html.escape(str(row.get(column) if row.get(column) is not None else '—'))}</td>"
            for column in columns
        ) + "</tr>"
        for row in visible
    )
    st.markdown(
        f'<div style="overflow-x:auto"><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>',
        unsafe_allow_html=True,
    )
    if max_rows is not None and len(data) > max_rows:
        st.caption(f"Showing the first {max_rows} of {len(data):,} matching rows.")


def show_chart(figure, alt: str) -> None:
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(8,8,25,0.72)",
        font_color="#e4e5ff",
        colorway=["#858aff", "#b1a0ff", "#65c7ff", "#ed83c7"],
        margin={"l": 12, "r": 12, "t": 55, "b": 12},
    )
    st.plotly_chart(figure, width="stretch", alt=alt)


@st.dialog("Choose ranking", width="small", position="center", icon="🎾")
def ranking_dialog(options: list[str]) -> None:
    st.write("Select the doubles tour you want to explore.")
    descriptions = {
        "All": "Show all available tours",
        "ATP": "Men’s doubles rankings",
        "WTA": "Women’s doubles rankings",
    }
    selected = st.radio(
        "Ranking tour",
        options,
        captions=[descriptions.get(option, "Doubles rankings") for option in options],
        key="_ranking_dialog_choice",
    )
    st.divider()
    save, cancel = st.columns(2)
    if save.button("Save changes", type="primary", use_container_width=True, key="save_ranking_dialog"):
        st.session_state["ranking_filter"] = selected
        st.rerun()
    if cancel.button("Cancel", use_container_width=True, key="cancel_ranking_dialog"):
        st.rerun()


st.markdown(
    '<div class="hero-panel"><div class="hero-kicker">SportRadar · Tennis data</div>'
    '<div class="hero-title">🎾 Tennis Game Analytics</div>'
    '<p class="hero-copy">Explore doubles rankings, global competitions, and tennis venues from your local database.</p></div>',
    unsafe_allow_html=True,
)

try:
    counts = read_data(
        "SELECT 'Categories' AS label, COUNT(*) AS total FROM categories "
        "UNION ALL SELECT 'Competitions', COUNT(*) FROM competitions "
        "UNION ALL SELECT 'Complexes', COUNT(*) FROM complexes "
        "UNION ALL SELECT 'Venues', COUNT(*) FROM venues "
        "UNION ALL SELECT 'Competitors', COUNT(*) FROM competitors "
        "UNION ALL SELECT 'Ranking rows', COUNT(*) FROM competitor_rankings"
    )
except Exception:
    st.info(
        "I couldn't read the project database yet. Run the three collector commands "
        "shown in the README, then refresh this page."
    )
    st.stop()

totals = {row["label"]: row["total"] for row in counts}
metric_columns = st.columns(6)
for column, row in zip(metric_columns, counts):
    column.metric(row["label"], f"{totals[row['label']]:,}")

players_tab, competitions_tab, venues_tab, countries_tab = st.tabs(
    ["Player Explorer", "Competition Insights", "Venue Insights", "Country Analysis"]
)

with players_tab:
    st.subheader("Find a doubles competitor")
    rankings = read_data(
        "SELECT r.ranking_name, r.gender, r.rank, c.name AS competitor, "
        "c.country, r.points, r.movement, r.competitions_played, r.year, r.week "
        "FROM competitor_rankings r JOIN competitors c ON c.id = r.competitor_id "
        "ORDER BY r.rank ASC"
    )
    if not rankings:
        st.info("No ranking rows found. Run the rankings collector from the project terminal.")
    else:
        search = st.text_input("Search by player name or country", placeholder="For example, Harri or Finland")
        st.session_state.setdefault("ranking_filter", "All")
        st.session_state.setdefault("country_filter", "All")
        filter_columns = st.columns(2)
        ranking_options = ["All"] + sorted({row["ranking_name"] for row in rankings if row["ranking_name"]})
        country_options = ["All"] + sorted({row["country"] for row in rankings if row["country"]})
        if st.session_state["ranking_filter"] not in ranking_options:
            st.session_state["ranking_filter"] = "All"
        if st.session_state["country_filter"] not in country_options:
            st.session_state["country_filter"] = "All"
        with filter_columns[0]:
            st.caption("Ranking")
            if st.button(
                f"🎾  {st.session_state['ranking_filter']}  ·  Edit",
                use_container_width=True,
                key="open_ranking_dialog",
            ):
                st.session_state["_ranking_dialog_choice"] = st.session_state["ranking_filter"]
                ranking_dialog(ranking_options)
        selected_ranking = st.session_state["ranking_filter"]
        selected_country = filter_columns[1].selectbox(
            "Country", country_options, key="country_filter"
        )
        shown = [
            row for row in rankings
            if (selected_ranking == "All" or row["ranking_name"] == selected_ranking)
            and (selected_country == "All" or row["country"] == selected_country)
        ]
        if search.strip():
            search_text = search.strip().casefold()
            shown = [
                row for row in shown
                if search_text in str(row.get("competitor") or "").casefold()
                or search_text in str(row.get("country") or "").casefold()
            ]

        if shown:
            player_names = list(dict.fromkeys(row["competitor"] for row in shown))
            selected_player = st.selectbox("Choose a competitor to inspect", player_names)
            player = next(row for row in shown if row["competitor"] == selected_player)
            st.markdown(f"### {player['competitor']}")
            player_columns = st.columns(4)
            player_columns[0].metric("Ranking", f"#{int(player['rank'])}" if player["rank"] is not None else "—")
            player_columns[1].metric("Tour", str(player["ranking_name"]))
            player_columns[2].metric("Country", str(player["country"] or "Unknown"))
            player_columns[3].metric("Points", f"{int(player['points']):,}" if player["points"] is not None else "—")
            st.caption(
                f"Ranking snapshot: week {int(player['week'])}, {int(player['year'])}. "
                f"Competitions played: {int(player['competitions_played']) if player['competitions_played'] is not None else 'not listed'}."
            )
            st.markdown("#### Matching competitors")
        else:
            st.info("No competitors match those filters. Try a shorter search or choose All.")

        show_table(shown, max_rows=100)
        if shown:
            chart_data = sorted(shown, key=lambda row: (row["rank"] is None, row["rank"] or 0))[:15]
            chart_data.sort(key=lambda row: row["points"] or 0)
            st.caption("Points for the top 15 matching competitors.")
            figure = go.Figure(
                go.Bar(
                    x=[row["points"] or 0 for row in chart_data],
                    y=[row["competitor"] for row in chart_data],
                    orientation="h",
                    marker_color="#858aff",
                    hovertemplate="%{y}<br>%{x:,} points<extra></extra>",
                )
            )
            figure.update_layout(title="Ranking points", xaxis_title="Points", yaxis_title="Competitor")
            show_chart(figure, alt="Ranking points for the top matching competitors")

with competitions_tab:
    st.subheader("Competitions by category")
    competition_data = read_data(
        "SELECT COALESCE(c.name, 'Uncategorized') AS category, COUNT(*) AS competitions "
        "FROM competitions p LEFT JOIN categories c ON c.id = p.category_id "
        "GROUP BY category ORDER BY competitions DESC"
    )
    chart_data = sorted(competition_data, key=lambda row: row["competitions"])[:20]
    figure = go.Figure(
        go.Bar(
            x=[row["competitions"] for row in chart_data],
            y=[row["category"] for row in chart_data],
            orientation="h",
            marker_color="#858aff",
            hovertemplate="%{y}<br>%{x:,} competitions<extra></extra>",
        )
    )
    figure.update_layout(xaxis_title="Competitions", yaxis_title="Category")
    show_chart(figure, alt="Competition counts for the largest categories")
    st.caption("Showing the 20 categories with the most competitions.")
    show_table(competition_data)

with venues_tab:
    st.subheader("Venues by country")
    venue_data = read_data(
        "SELECT COALESCE(country_name, 'Unknown') AS country, COUNT(*) AS venues "
        "FROM venues GROUP BY country ORDER BY venues DESC"
    )
    chart_data = sorted(venue_data, key=lambda row: row["venues"])[:20]
    figure = go.Figure(
        go.Bar(
            x=[row["venues"] for row in chart_data],
            y=[row["country"] for row in chart_data],
            orientation="h",
            marker_color="#b1a0ff",
            hovertemplate="%{y}<br>%{x:,} venues<extra></extra>",
        )
    )
    figure.update_layout(xaxis_title="Venues", yaxis_title="Country")
    show_chart(figure, alt="Venue counts for the countries with the most venues")
    st.caption("Showing the 20 countries with the most listed venues.")
    show_table(venue_data)

with countries_tab:
    st.subheader("Tennis footprint by country")
    ranking_countries = read_data(
        "SELECT c.country_code, COALESCE(c.country, 'Unknown') AS country, "
        "COUNT(DISTINCT c.id) AS ranked_players, "
        "ROUND(AVG(r.rank), 1) AS average_rank "
        "FROM competitors c LEFT JOIN competitor_rankings r ON r.competitor_id = c.id "
        "GROUP BY c.country_code, c.country ORDER BY ranked_players DESC"
    )
    country_venues = read_data(
        "SELECT country_code, COALESCE(country_name, 'Unknown') AS venue_country, COUNT(*) AS venues "
        "FROM venues GROUP BY country_code, country_name"
    )
    country_index = {}
    for row in ranking_countries:
        code = row["country_code"]
        name = row["country"] or "Unknown"
        key = ("code", code.upper()) if code else ("name", name.casefold())
        country_index.setdefault(key, {
            "country": name, "ranked_players": 0, "_rank_total": 0.0, "venues": 0
        })
        country_index[key]["ranked_players"] += row["ranked_players"] or 0
        if row["average_rank"] is not None:
            country_index[key]["_rank_total"] += row["average_rank"] * (row["ranked_players"] or 0)

    for row in country_venues:
        code = row["country_code"]
        name = row["venue_country"] or "Unknown"
        key = ("code", code.upper()) if code else ("name", name.casefold())
        country_index.setdefault(key, {
            "country": name, "ranked_players": 0, "_rank_total": 0.0, "venues": 0
        })
        country_index[key]["venues"] += row["venues"] or 0
        if country_index[key]["country"] == "Unknown":
            country_index[key]["country"] = name

    country_summary = []
    for values in country_index.values():
        players = values["ranked_players"]
        country_summary.append({
            "country": values["country"],
            "ranked_players": players,
            "average_rank": round(values["_rank_total"] / players, 1) if players else 0,
            "venues": values["venues"],
        })
    country_summary.sort(key=lambda row: row["ranked_players"], reverse=True)
    chart_data = sorted(country_summary[:20], key=lambda row: row["ranked_players"])
    figure = go.Figure(
        go.Bar(
            x=[row["ranked_players"] for row in chart_data],
            y=[row["country"] for row in chart_data],
            orientation="h",
            marker={
                "color": [row["venues"] for row in chart_data],
                "colorscale": "Viridis",
                "colorbar": {"title": "Venues"},
            },
            customdata=[row["venues"] for row in chart_data],
            hovertemplate="%{y}<br>%{x:,} ranked competitors<br>%{customdata:,} venues<extra></extra>",
        )
    )
    figure.update_layout(
        xaxis_title="Ranked competitors",
        yaxis_title="Country",
        title="Ranked competitors and tennis venues by country",
    )
    show_chart(figure, alt="Ranked doubles competitors and tennis venues by country")
    st.caption("Counts describe the collected doubles rankings snapshot and listed venues.")
    show_table(country_summary)

st.divider()
st.caption("Data is read from data/tennis_analytics.db. Refresh this page after collecting new feeds.")
