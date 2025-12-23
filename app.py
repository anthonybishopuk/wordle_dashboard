import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import datetime
import numpy as np
from datetime import timedelta
from stats import get_wordle_answer, overall_score_distribution, player_score_distribution, outright_wins, format_duration, player_summary, average_scores, daily_average, quickest_group_solve, best_day, worst_day, longest_streak, avg_score_by_player, outright_best_streak, shared_best_streak
from charts import score_distribution, chart_avg_score, chart_win_rate, chart_score_timeline, chunk_list, monthly_dashboard_scores
import plotly.express as px
import plotly.graph_objects as go
import random

df = pd.read_csv("data/wordle_clean.csv", engine="python")
answers_df = pd.read_csv("data/wordle_answers.csv", parse_dates=["date"])
answers_df["date"] = pd.to_datetime(answers_df["date"].dt.date)

df["datetime"] = pd.to_datetime(df["datetime"])
df["date"] = pd.to_datetime(df["date"]).dt.date
df["score"] = pd.to_numeric(df["score"], errors="coerce")
df["failed"] = df["failed"].fillna(False).astype(bool)

st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        html, body, * {
            font-family: 'Inter', sans-serif !important;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
            
<style>
            
    @media (max-width: 768px) {
    .stColumn > div {
        min-width: 100% !important;
    }        
                        
    .main {
        padding: 2rem;
    }

    h1, h2, h3 {
        font-weight: 600;
        color: #333;
    }

    h1 {
        font-size: 3rem;
    }
            
    hr {
        border: none;
        border-top: 1px solid #ddd;
    } 
            
    h1, h2, h3 {
        margin-bottom: 0.5rem !important;
    }

            
</style>
        """, unsafe_allow_html=True)

st.markdown("""
<style>
            
div[data-testid="stLayoutWrapper"]:has([data-testid="stPlotlyChart"]) {
    background: #ffffff;
    border: 1px solid rgba(0,0,0,0.08);
    border-radius: 12px;
    padding: 12px 14px 6px 14px;
    margin-bottom: 18px;
    box-shadow: 0 6px 16px rgba(0,0,0,0.06);
}



</style>
        """, unsafe_allow_html=True)



# start of dashboard

col_logo, col_title = st.columns([1, 8])

with col_logo:
    st.image("img/wordle-icon.svg")

with col_title:
    st.title("Wordle Dashboard")

st.header("Group Stats")

# define last month for dashboard/cards
today = pd.Timestamp.today().normalize()
last_month_start = (today - pd.DateOffset(months=1)).replace(day=1)
last_month_end = today.replace(day=1) - pd.Timedelta(days=1)

df["date"] = pd.to_datetime(df["date"])
last_month_df = df[
    (df["date"] >= last_month_start) &
    (df["date"] <= last_month_end)
]

players = last_month_df["player"].unique()

monthly_summary = pd.DataFrame(
    [player_summary(last_month_df, p) for p in players]
)

chart_df = monthly_summary[
    ["player", "avg_score", "ones", "twos"]
].sort_values("avg_score")

# Monthly chart
fig_monthly = monthly_dashboard_scores(chart_df)
with st.container():
    st.plotly_chart(fig_monthly, width="stretch")

# score distribution
fig3 = score_distribution(last_month_df)

with st.container():

    st.plotly_chart(fig3, width="stretch")



st.markdown("<hr style='margin: 2rem 0;'>", unsafe_allow_html=True)
st.write("")


# player cards
st.header("Player Summaries")
st.markdown("""
    <style>
        .card {
            max-width: 100%;
            background: linear-gradient(180deg, #fafafa 0%, #f1f1f1 100%);
            background-color: #f7f7f7;
            padding: 20px;
            margin-bottom: 20px;
            border: 1px solid;
            border-radius: 14px;
            box-shadow: 0px 1px 2px rgba(0,0,0,0.1);
            text-align: center;
        }

        .card h3 {
            text-align: left;
            font-size: 1.4rem;
            margin-bottom: 10px;
            text-align: center;
            font-weight: 600;
            letter-spacing: -0.3px;
            
        }

       .stat-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 4px 0;
        }

        .card .value {
            font-size: 1.2rem;
            font-weight: 600;
        }

        .card .label {
            font-size: 0.9rem;
            color: #555;
        }
            
        .card:hover {
            transform: translateY(-3px);
            box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
            transition: 0.2s ease;
        }
            
        .int-card {
            background: #fff;
            border: 1px solid #e5e5e5;
            padding: 16px 20px;
            border-radius: 10px;
            margin-bottom: 15px;
        }
        
        .int-card h4 {
            margin: 0;
            color: #444;
            font-weight: 600;
        }
            
        .int-card .value {
            font-size: 1.2rem;
            margin-top: 8px;
            font-weight: 700;
        }
        
        .section-bg {
            background-color: #fafafa;
            padding: 30px;
            border-radius: 16px;
            margin-bottom: 30px;
            border: 1px solid #eee;
        }
            
        .wordle-answer {
            display: inline-flex !important;
            flex-direction: row !important;
            margin-top: 6px;
            gap: 6px;
        }
             
        .wordle-name {
            margin-bottom: 12px;
            display: inline-flex !important;
            gap: 6px;
            flex-direction: row;
            flex-wrap: wrap;
        }
            
        .wordle-tile {
            display: inline-flex;
            width: 34px;
            height: 34px;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            color: #fff;
            border-radius: 6px;
        }
        div[data-testid="stDataFrame"] {
            font-size: 14px;
        }

        div[data-testid="stDataFrame"] th {
            background-color: #fafafa;
            color: #666;
            font-weight: 500;
        }

        div[data-testid="stDataFrame"] td {
            color: #444;
        } 
    </style>
""", unsafe_allow_html=True)


def tile_colour():
    return random.choices(
        ["#6aaa64", "#FFC425"],
        weights=[0.7, 0.3],
        k=1
    )[0]


def render_wordle_name(name):
    tiles = []

    for letter in name.upper():
        colour = tile_colour()
        tiles.append(f"""<div class="wordle-tile" style="background-color: {colour};">{letter}</div>""") 

    tiles_html = "".join(tiles)
    return f"""<div class="wordle-name">{tiles_html}</div>"""


def render_wordle_answer(word):
    tiles = []
    for letter in word.upper():
        colour = "#6aaa64"
        tiles.append(
            f"<div class='wordle-tile' style='background-color:{colour}'>{letter}</div>"
        )

    return f'<div class="wordle-answer">{''.join(tiles)}</div>'


players = sorted(df["player"].unique())

for row_players in chunk_list(players, 2):
    cols = st.columns(2)

    for col, p in zip(cols, row_players):
        summary = player_summary(df, p)
        with col:
            st.markdown(f"""
                <div class="card">{render_wordle_name(summary['player'])}
                <div class="stat-row">
                    <div class="label">Games Attempted</div>
                    <div class="value">{summary['games']}</div>
                </div>
                <div class="stat-row">
                    <div class="label">Games Solved</div>
                    <div class="value">{summary["solved"]} ({summary["solved percentage"]}%)</div>
                </div>
                <div class="stat-row">
                    <div class="label">Average Score</div>
                    <div class="value">{summary["avg_score"]}</div>
                </div>
                <div class="stat-row">
                    <div class="label">1s / 2s</div>
                    <div class="value">{summary["ones"]} / {summary["twos"]}</div>
                </div>
                <div class="stat-row">
                    <div class="label">Longest Solve Streak</div>
                    <div class="value">{summary["longest_streak"]}</div>
                </div>
                <div class="stat-row">
                    <div class="label">Outright Best Score Streak</div>
                    <div class="value">{summary["outright_best_streak"]}</div>
                </div>
                </div>
    """, unsafe_allow_html=True)

st.markdown("<hr style='margin: 2rem 0;'>", unsafe_allow_html=True)
st.write("")

# other stats

best_date, best_avg = best_day(df)
worst_date, failures, worst_avg = worst_day(df)
day, duration, first, last = quickest_group_solve(df, players)

    
best_answer = get_wordle_answer(answers_df, best_date)
worst_answer = get_wordle_answer(answers_df, worst_date)
fast_answer = get_wordle_answer(answers_df, day)
bullseyes = get_wordle_answer(answers_df, pd.to_datetime("2024-12-30"))

st.markdown(f"""
<div class="section-bg">

<h2>Other Wordle stats</h2>

<div class="card-grid">

<div class="int-card">
    <h3>😎 Easiest</h3>
    <div class="stat-row"><div class="label">Avg Score</div><div class="value">{best_avg:.2f}</div></div>
    <div class="stat-row"><div class="label">Answer</div><div class="value">{render_wordle_answer(best_answer)}</div></div>
    <div class="stat-row"><div class="label">Date</div><div class="value">{best_date.strftime("%d %b %Y")}</div></div>
</div>

<div class="int-card">
    <h3>👟 Fastest</h3>
    <div class="stat-row"><div class="label">Duration</div><div class="value">{format_duration(duration)}</div></div>
    <div class="stat-row"><div class="label">Answer</div><div class="value">{render_wordle_answer(fast_answer)}</div></div>
    <div class="stat-row"><div class="label">Date</div><div class="value">{day.strftime("%d %b %Y")}</div></div>
</div>

<div class="int-card">
    <h3>💀 Toughest</h3>
    <div class="stat-row"><div class="label">Avg Score</div><div class="value">{worst_avg:.2f}</div></div>
    <div class="stat-row"><div class="label">Failures</div><div class="value">{failures}</div></div>
    <div class="stat-row"><div class="label">Answer</div><div class="value">{render_wordle_answer(worst_answer)}</div></div>
    <div class="stat-row"><div class="label">Date</div><div class="value">{worst_date.strftime("%d %b %Y")}</div></div>
</div>
</div>

</div>
""", unsafe_allow_html=True)

one_hit_df = df[df["score"] == 1]
one_hit_df["date"] = pd.to_datetime(one_hit_df["date"]).dt.date
answers_df["date"] = pd.to_datetime(answers_df["date"]).dt.date

one_hit_df = one_hit_df.merge(
    answers_df,
    on="date",
    how="left"
)

one_hit_table = one_hit_df[["date", "player", "answer"]].copy()
one_hit_table = one_hit_table.rename(columns={
    "date": "Date",
    "player": "Player",
    "answer": "Word",
})
one_hit_table = one_hit_table.sort_values("Date", ascending=False)
one_hit_table["Date"] = pd.to_datetime(one_hit_table["Date"]).dt.strftime("%d %b %Y")
one_hit_table["Word"] = one_hit_table["Word"].str.upper()


st.markdown("### One-Hit Wonders")
st.markdown(
    "<p style='color: #777; margin-top:-10px'>Solved in a single</p>", 
    unsafe_allow_html=True
)

st.dataframe(
    one_hit_table,
    width="stretch",
    hide_index=True,
)