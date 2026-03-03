"""Premier League Intelligence — Streamlit Dashboard."""

from __future__ import annotations

import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlalchemy as sa
import streamlit as st

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="PL Intelligence",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Database connection
# ---------------------------------------------------------------------------

@st.cache_resource
def get_engine() -> sa.Engine:
    user = os.getenv("POSTGRES_USER", "pl_intel")
    password = os.getenv("POSTGRES_PASSWORD", "change_me")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "pl_analytics")
    url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"
    return sa.create_engine(url)


@st.cache_data(ttl=300)
def load_table(table: str, schema: str = "marts") -> pd.DataFrame:
    engine = get_engine()
    try:
        return pd.read_sql_table(table, engine, schema=schema)
    except Exception as e:
        st.error(f"Could not load `{schema}.{table}`: {e}")
        return pd.DataFrame()


# ---------------------------------------------------------------------------
# Form chip helper
# ---------------------------------------------------------------------------

def render_form_chips(form_string: str) -> str:
    """Convert form string (e.g. 'WDWLW') into coloured HTML chips."""
    if not isinstance(form_string, str):
        return ""
    colours = {"W": "#27ae60", "D": "#f39c12", "L": "#e74c3c"}
    chips = []
    for ch in form_string:
        bg = colours.get(ch.upper(), "#aaa")
        chips.append(
            f'<span style="background:{bg};color:white;border-radius:4px;'
            f'padding:2px 7px;margin:1px;font-weight:bold;">{ch.upper()}</span>'
        )
    return "".join(chips)


# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------

st.title("⚽ Premier League Intelligence")
st.caption("Data: football-data.org · understat · football-data.co.uk")

# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------

tab_table, tab_form, tab_title, tab_rel, tab_players = st.tabs(
    ["📊 League Table", "🔥 Form Guide", "🏆 Title Race", "⬇️ Relegation Battle", "👟 Player Stats"]
)

# ── Tab 1: League Table ─────────────────────────────────────────────────────

with tab_table:
    st.subheader("Season Summary")
    df = load_table("mart_season_summary")
    if df.empty:
        st.info("No data yet — run the Dagster pipeline first.")
    else:
        seasons = sorted(df["season"].unique(), reverse=True)
        selected_season = st.selectbox("Season", seasons, key="table_season")
        df_season = df[df["season"] == selected_season].sort_values("position")

        # Colour overperformance
        def colour_overperf(val):
            if pd.isna(val):
                return ""
            if val > 3:
                return "color: green; font-weight: bold"
            if val < -3:
                return "color: red; font-weight: bold"
            return ""

        display_cols = [
            "position", "team_name", "played", "won", "drawn", "lost",
            "goals_for", "goals_against", "goal_difference", "points",
            "xg_for", "xg_against", "xg_pts_estimate", "overperformance_index",
        ]
        available = [c for c in display_cols if c in df_season.columns]
        styled = (
            df_season[available]
            .rename(columns={
                "team_name": "Team", "position": "Pos", "played": "P",
                "won": "W", "drawn": "D", "lost": "L",
                "goals_for": "GF", "goals_against": "GA", "goal_difference": "GD",
                "points": "Pts", "xg_for": "xGF", "xg_against": "xGA",
                "xg_pts_estimate": "xG Pts", "overperformance_index": "OvPerf",
            })
            .style.applymap(colour_overperf, subset=["OvPerf"] if "OvPerf" in available else [])
            .format({"xGF": "{:.1f}", "xGA": "{:.1f}", "xG Pts": "{:.1f}", "OvPerf": "{:+.1f}"}, na_rep="-")
        )
        st.dataframe(styled, use_container_width=True, hide_index=True)


# ── Tab 2: Form Guide ────────────────────────────────────────────────────────

with tab_form:
    st.subheader("Form Guide — Last 5 Matches")
    df_form = load_table("mart_form_guide")
    if df_form.empty:
        st.info("No data yet — run the Dagster pipeline first.")
    else:
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("### Current Form")
            for _, row in df_form.iterrows():
                pos = f"#{int(row['position'])}" if pd.notna(row.get("position")) else "—"
                chips = render_form_chips(row.get("form_string", ""))
                ppg = row.get("ppg_last5", 0)
                streak = row.get("streak_label", "")
                st.markdown(
                    f"**{pos} {row['team']}** &nbsp; {chips} &nbsp; "
                    f"PPG: `{ppg}` &nbsp; Streak: `{streak}`",
                    unsafe_allow_html=True,
                )
        with col2:
            st.markdown("### PPG Last 5")
            df_bar = df_form.sort_values("ppg_last5", ascending=True).tail(10)
            fig = px.bar(
                df_bar, x="ppg_last5", y="team", orientation="h",
                color="ppg_last5", color_continuous_scale="RdYlGn",
                labels={"ppg_last5": "PPG", "team": ""},
            )
            fig.update_layout(showlegend=False, height=400, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)


# ── Tab 3: Title Race ────────────────────────────────────────────────────────

with tab_title:
    st.subheader("Title Race — Cumulative Points (Top 6)")
    df_title = load_table("mart_title_race")
    if df_title.empty:
        st.info("No data yet — run the Dagster pipeline first.")
    else:
        fig = px.line(
            df_title,
            x="gameweek",
            y="cumulative_pts",
            color="team",
            markers=True,
            labels={"gameweek": "Gameweek", "cumulative_pts": "Cumulative Points", "team": "Team"},
        )
        fig.update_layout(
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=500,
        )
        st.plotly_chart(fig, use_container_width=True)


# ── Tab 4: Relegation Battle ─────────────────────────────────────────────────

with tab_rel:
    st.subheader("Relegation Battle — Cumulative Points (Bottom 6)")
    df_rel = load_table("mart_relegation")
    if df_rel.empty:
        st.info("No data yet — run the Dagster pipeline first.")
    else:
        fig = px.line(
            df_rel,
            x="gameweek",
            y="cumulative_pts",
            color="team",
            markers=True,
            labels={"gameweek": "Gameweek", "cumulative_pts": "Cumulative Points", "team": "Team"},
        )
        # Add relegation zone indicator (bottom 3 would be below ~35 pts at GW38)
        fig.add_hline(
            y=35, line_dash="dash", line_color="red",
            annotation_text="~Relegation threshold",
            annotation_position="bottom right",
        )
        fig.update_layout(
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=500,
        )
        st.plotly_chart(fig, use_container_width=True)


# ── Tab 5: Player Stats ──────────────────────────────────────────────────────

with tab_players:
    st.subheader("Player Rankings")
    df_players = load_table("mart_player_rankings")
    if df_players.empty:
        st.info("No data yet — run the Dagster pipeline first.")
    else:
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            teams = ["All"] + sorted(df_players["team_name"].dropna().unique().tolist())
            selected_team = st.selectbox("Team", teams, key="player_team")
        with col2:
            min_goals = st.number_input("Min Goals", min_value=0, value=0, step=1)
        with col3:
            sort_by = st.selectbox(
                "Sort by",
                ["goals", "assists", "xg", "goals_per_90", "xg_overperformance"],
                format_func=lambda x: x.replace("_", " ").title(),
            )

        df_filtered = df_players.copy()
        if selected_team != "All":
            df_filtered = df_filtered[df_filtered["team_name"] == selected_team]
        df_filtered = df_filtered[df_filtered["goals"] >= min_goals]
        df_filtered = df_filtered.sort_values(sort_by, ascending=False, na_position="last")

        display_cols = [
            "player_name", "team_name", "goals", "assists", "penalties",
            "matches", "minutes", "xg", "xa", "goals_per_90", "xg_per_90",
            "xg_overperformance",
        ]
        available = [c for c in display_cols if c in df_filtered.columns]

        st.dataframe(
            df_filtered[available]
            .rename(columns={
                "player_name": "Player", "team_name": "Team",
                "goals": "G", "assists": "A", "penalties": "Pen",
                "matches": "Apps", "minutes": "Mins",
                "xg": "xG", "xa": "xA",
                "goals_per_90": "G/90", "xg_per_90": "xG/90",
                "xg_overperformance": "xG OvPerf",
            })
            .reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
        )

        # Scatter: goals vs xG
        st.markdown("---")
        st.markdown("#### Goals vs xG")
        fig_scatter = px.scatter(
            df_filtered,
            x="xg", y="goals",
            text="player_name",
            hover_data=["team_name", "matches"],
            labels={"xg": "Expected Goals (xG)", "goals": "Actual Goals"},
        )
        fig_scatter.add_shape(
            type="line", line=dict(dash="dash", color="grey"),
            x0=0, y0=0,
            x1=df_filtered["xg"].max() if not df_filtered.empty else 30,
            y1=df_filtered["xg"].max() if not df_filtered.empty else 30,
        )
        fig_scatter.update_traces(textposition="top center", textfont_size=9)
        fig_scatter.update_layout(height=500)
        st.plotly_chart(fig_scatter, use_container_width=True)
