import pandas as pd
import datetime
from datetime import timedelta


def average_scores(df):
    return df[~df["failed"] & df["score"].notna()].groupby("player")["score"].mean().sort_values()


def player_summary(df, player):
    d = df[df["player"] == player]

    total_games = len(d)
    fails = int(d["failed"].sum())
    solved = total_games - fails
    
    avg_score = d[~d["failed"] & d["score"].notna()]["score"].mean()
    best = d[~d["failed"] & d["score"].notna()]["score"].min()
    ones = (d["score"] == 1).sum()
    twos = (d["score"] == 2).sum()
    
    success_dates_list = df[
        (df["player"] == player) &
        (~df["failed"]) &
        (df["score"].notna())
    ]["date"].tolist()

    longest = longest_streak(success_dates_list)
    
    return {
        "player": player,
        "games": total_games,
        "solved": solved,
        "fails": fails,
        "solved percentage": round(float(solved / total_games) * 100, 2),
        "avg_score": round(float(avg_score), 2) if pd.notna(avg_score) else None,
        "best_score": int(best) if pd.notna(best) else None,
        "ones": int(ones),
        "twos": int(twos),
        "longest_streak": longest,
        "outright_best_streak": outright_best_streak(df, player),
        "shared_best_streak": shared_best_streak(df, player)
    }


def daily_average(df):
    return df[~df["failed"] & df["score"].notna()].groupby("date")["score"].mean().sort_values()


def best_day(df):
    daily_avg = df[~df["failed"]].groupby("date")["score"].mean()
    best_date = daily_avg.idxmin()
    return best_date, daily_avg.loc[best_date]


def worst_day(df):
    temp = df.copy()

    temp["score_filled"] = temp["score"]
    temp.loc[temp["failed"], "score_filled"] = 7

    daily_avg = temp.groupby("date")["score"].mean()
    
    worst_date = daily_avg.idxmax()
    
    day_df = df[df["date"] == worst_date]
    failures = day_df["failed"].sum()
    
    return worst_date, failures, daily_avg.loc[worst_date]


def quickest_group_solve(df, players_required):
    candidates = []
    for day, g in df.groupby("date"):
        present = set(g[~g["failed"] & g["score"].notna()]["player"].unique())
        if set(players_required).issubset(present):
            times = g[~g["failed"] & g["score"].notna()]["datetime"]
            first = times.min()
            last = times.max()
            duration = last - first
            candidates.append((day, duration, first, last))
     
    if not candidates:
        return None, None, None, None
    candidates.sort(key=lambda x: x[1])
    return candidates[0]


def longest_streak(dates):
    if not dates:
        return 0
    dates = sorted(set(dates))
    longest = 1
    current = 1

    for i in range(1, len(dates)):
        if (dates[i] - dates[i-1]).days == 1:
            current += 1
        else:
            longest = max(longest, current)
            current = 1
    return max(longest, current)


def avg_score_by_player(df):
    temp = df[~df["failed"] & df["score"].notna()]
    result = temp.groupby("player")["score"].mean().reset_index()
    result = result.rename(columns={"score": "avg_score"})
    return result


def daily_best_scores(df):
    results = []
    for date, group in df.groupby("date"):
        sub = group[~group["failed"] & group["score"].notna()]
        if sub.empty:
            continue

        best = sub["score"].min()
        winners = sub[sub["score"] == best]["player"].tolist()

        results.append({
            "date": date,
            "best score": best,
            "winners": winners
        })

    return results


def outright_best_streak(df, player):
    daily = daily_best_scores(df)
    streak = 0
    max_streak = 0

    for entry in sorted(daily, key=lambda x: x["date"]):
        winners = entry["winners"]

        if winners == [player]:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0
    
    return max_streak


def shared_best_streak(df, player):
    daily = daily_best_scores(df)
    streak = 0
    max_streak = 0
    for entry in sorted(daily, key=lambda x: x["date"]):
        if player in entry["winners"]:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0
    return max_streak


def format_duration(td):
    total_seconds = int(td.total_seconds())
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    return f"{minutes} mins {seconds} secs"


def outright_wins(df, players_required):
    wins = {p: 0 for p in players_required}

    for day, g in df.groupby("date"):
        played = set(g["player"])
        if not set(players_required).issubset(played):
            continue
    
        valid = g[~g["failed"]]

        if valid.empty:
            continue
        
        min_score = valid["score"].min()
        winners = valid[valid["score"] == min_score]["player"].tolist()

        if len(winners) == 1:
            wins[winners[0]] += 1
    
    print(wins)
    return wins

def overall_score_distribution(df):
    return df[~df["failed"]]["score"].value_counts().sort_index()


def player_score_distribution(df):
    return (
        df[~df["failed"]]
        .groupby("player")["score"]
        .value_counts()
        .unstack(fill_value=0)
        .sort_index(axis=1)
    )


def get_wordle_answer(answers_df, date):
    target = pd.to_datetime(date).date()

    df_dates = pd.to_datetime(answers_df["date"]).dt.date

    row = answers_df.loc[df_dates == target, "answer"]

    return row.iloc[0] if not row.empty else "-"


