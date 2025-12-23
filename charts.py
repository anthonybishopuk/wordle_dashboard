import plotly.express as px
import pandas as pd
from stats import player_summary
import plotly.graph_objects as go

TITLE_FONT = dict(
    family="Inter, sans-serif",
    size=24,
    weight=700,
)

def chart_avg_score(avg_df):
    fig = px.bar(
        avg_df,
        x="player",
        y="avg_score",
        text_auto=True,
        title="All-time Average Guesses per Player",
        labels={"avg_score": "Average Score", "player": "Player"}
    )
    
    max_val = avg_df["avg_score"].max()
    fig.update_traces(
        texttemplate="%{y:.2f}%", 
        textposition="outside", 
        marker_color="#6AAA64",
        marker_line_color="#999",
        marker_line_width=1,
    )

    fig.update_layout(
        yaxis=dict(range=[0, max_val * 1.15]),
        height=350,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin=dict(l=40, r=40, t=80, b=40),
        title=dict(
            font=dict(size=24)),
        font=dict(size=14, family="Inter, sans-serif"),
    )

    return fig


def chart_win_rate(df):
    players = sorted(df["player"].unique())
    summaries = [player_summary(df, p) for p in players]

    plot_df = pd.DataFrame({
        "player": [s["player"] for s in summaries],
        "solve_percentage": [s["solved percentage"] for s in summaries],
    })

    fig = px.bar(
        plot_df,
        x="player",
        y="solve_percentage",
        title="Solve % per Player",
        text="solve_percentage",
        labels={"solve_percentage": "Solve %", "player": "Player"},
    )

    fig.update_traces(
        texttemplate="%{text:.1f}%", 
        textposition="outside", 
        marker_color="#6AAA64"
    )

    fig.update_layout(yaxis=dict(range=[0, 110]))

    return fig


def chart_score_timeline(df, selected_players=None):
    if selected_players:
        df = df[df["player"].isin(selected_players)]

    df["date"] = pd.to_datetime(df["date"])

    fig = px.line(
        df,
        x="date",
        y="score",
        color="player",
        markers=False,
        line_shape="linear",
        hover_data=["player", "score", "date"]
    )

    fig.update_yaxes(
        autorange="reversed", 
        dtick=1, 
        title="Score"
    )

    fig.update_layout(
        title="Player Score Timeline",
        xaxis_title="Date",
        yaxis_title="Guesses (1 = best)",
        legend_title="Player",
        height=500,
        margin=dict(l=50, r=20, t=50, b=50)
    )

    fig.update_traces(
        text=df["score"], 
        textposition="top center", 
        marker_color="#6AAA64"
    )

    return fig

def chunk_list(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]


def score_distribution(df):
    dist = (
        df[~df["failed"]]["score"]
        .value_counts()
        .sort_index()
    )
    max_val = (df["score"].value_counts().max())
    
    fig = px.bar(
        dist,
        x=dist.values,
        y=dist.index,
        orientation="h",
        text=dist.values,
        labels={"x": "Count", "y": "Score"}
    )

    fig.update_traces (
        textposition="outside",
        marker_color="#6AAA64",
        marker_line_color="#999",
        marker_line_width=1,
    )

    fig.update_yaxes(
        autorange="reversed"
    )

    fig.update_layout(
        title=dict(text="Group Scores for last month", font=dict(size=24)),
        xaxis_title="Number of Games",
        yaxis_title="Guesses",
        bargap=0.2,
        height=350,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin=dict(l=40, r=40, t=80, b=40),
        font=dict(size=16, family="Inter, sans-serif"),
        xaxis=dict(range=[0, max_val * 1.15])
    )
    return fig


def monthly_dashboard_scores(df, title_suffix="Last Month"):
    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            y=df["player"],
            x=df["avg_score"],
            text=df["avg_score"].round(2),
            textposition="outside",
            orientation="h",
            cliponaxis=False,
        )
    )

    fig.update_layout(
        title=dict(
            text=f"Average Score ({title_suffix})", 
            font=dict(
                family="Inter, sans-serif",
                size=24,
                weight=700),
        ),
        xaxis=dict(),
        yaxis=dict(
            categoryorder="total descending"
        ),
        bargap=0.2,
        height=350,
        plot_bgcolor="#fff",
        paper_bgcolor="#fff",
        margin=dict(l=40, r=40, t=80, b=40),
        font=dict(size=14, family="Inter, sans-serif"),
        updatemenus=[
            {
                "buttons": [
                    {
                        "label": "Average Score",
                        "method": "update",
                        "args": [
                            {"x": [df["avg_score"]], "text": [df["avg_score"].round(2)]},
                            {
                                "title.text": "Average Score (Last Month)",
                                "xaxis.range": [0, df["avg_score"].max() * 1.15],
                                "yaxis.categoryorder": "total descending",
                            },
                        ],
                    },
                    {
                        "label": "Number of 2s",
                        "method": "update",
                        "args": [
                            {"x": [df["twos"]], "text": [df["twos"]],},
                            {
                                "title.text": "Number of 2s (Last Month)",
                                "xaxis.range": [0, max(1, df["twos"].max() * 1.15)],
                                "yaxis.categoryorder": "total ascending",
                            }
                    ],
                },
                ],
                "direction": "down",
                "showactive": True,
                "x": 1.0,
                "y": 1.15,
                "xanchor": "right",
                "yanchor": "top"
            }
        ]
    )
    fig.update_traces(
        textposition="outside",
        textfont=dict(
            family="Inter, sans-serif",
            size=14,
        ),
        marker_color="#6AAA64",
        marker_line_color="#999",
        marker_line_width=1,
    )

    return fig


