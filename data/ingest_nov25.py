import re
import pandas as pd
from datetime import datetime


def looks_like_start_date(line):
    return (
        line.startswith("[") and
        "]" in line and
        ":" in line
    )


def extract_scores(text):
    text = text.lower()

    scores = [int(s) for s in score_re.findall(text)]
    failed = bool(fail_re.search(text))

    return scores, failed


def classify_row(row):
    scores = row["score"]
    failed = row["failed"]
    msg = row["message"].lower()

    first_person = any(w in msg for w in [
        " i ", 
        " for me", 
        " my", 
        " here", 
        " from me", 
        " with a ", 
        " to start ", 
        "for starters", 
        "another ",
    ])
    collective = any(w in msg for w in [
        "everyone", 
        " all", 
        "everybody"
    ])

    if failed and scores:
        return "ambiguous"
    
    if scores:
        if first_person or not collective:
            return "self_score"
        return "other_score"
    
    if failed:
        return "self_fail"
    
    return "noise"


def apply_manual_fixes(message, scores):
    for key, new_scores in manual_fixes.items():
        if key in message:
            return new_scores
    return scores
    

def normalise_score(x):
    if isinstance(x, list) and len(x) == 1:
        return x[0]
    return pd.NA


messages = []
current = None

with open("../data/raw/_chat-4.txt", encoding="utf-8") as f:
    for line in f:
        line = line.rstrip()

        if looks_like_start_date(line):
            if current:
                messages.append(current)
            current = line
        else:
            if current:
                current += " " + line

    if current:
        messages.append(current)


pattern = re.compile(
    r"\[(\d{2}/\d{2}/\d{4}, \d{2}:\d{2}:\d{2})\] (.*?): (.*)"
)

parsed = []

for msg in messages:
    m = pattern.match(msg)
    if m:
        parsed.append({
            "datetime": m.group(1),
            "sender": m.group(2),
            "text": m.group(3)
        })

df = pd.DataFrame(parsed)
df["datetime"] = pd.to_datetime(df["datetime"], format="%d/%m/%Y, %H:%M:%S")

nov_df = df[
    (df["datetime"].dt.year == 2025) &
    (df["datetime"].dt.month == 11)
].copy()


fail_re = re.compile(
    r"\b(fail|failed|failure)\b", re.IGNORECASE
)
score_re = re.compile(
    r"\b([1-6])(?:st|nd|rd|th)?\b",
    re.IGNORECASE
)

wordle_df = nov_df.copy()


wordle_df["date"] = wordle_df["datetime"].dt.date
wordle_df["date"] = pd.to_datetime(wordle_df["date"], format="%d/%m/%Y")

wordle_df[["score", "failed"]] = wordle_df["text"].apply(
    lambda x: pd.Series(extract_scores(x))
)

# rename columns to match wordle_clean.csv (datetime, player, message, date, score, failed)
wordle_df.rename(columns={
    "sender": "player",
    "text": "message",
    }, inplace=True
)

# update player names to match
player_names = {
    "Dad": "Richard",
    "Bish": "Ant",
    "Mum": "Joan",
    "Daniel Owen": "Dan",
    "Sarah Owen": "Sarah",
}

wordle_df["player"] = wordle_df["player"].replace(player_names)

# add classification for filtering anomalous results
wordle_df["classification"] = wordle_df.apply(classify_row, axis=1)

# check details of other_scores to amend

#print(wordle_df[wordle_df["classification"] == "other_score"])
#print(wordle_df["classification"].value_counts())

# amend score/player/classification etc
wordle_df.loc[wordle_df["datetime"] == "2025-11-04 07:21:33", "classification"] = ["self_score"]
wordle_df.loc[wordle_df["datetime"] == "2025-11-08 07:20:36", "classification"] = ["self_score"]
wordle_df.loc[wordle_df["datetime"] == "2025-11-16 17:22:09", "classification"] = ["noise"]
wordle_df.loc[wordle_df["datetime"] == "2025-11-08 09:13:05", "classification"] = ["noise"]
wordle_df.loc[wordle_df["datetime"] == "2025-11-07 06:54:00", "classification"] = ["noise"]


# identify multiple self_scores on same day
self_scores = wordle_df[wordle_df["classification"] == "self_score"].copy()

dupes = self_scores[
    self_scores.duplicated(subset=["player", "date"], keep=False)
    ].sort_values(["player", "date", "datetime"])


# convert score column to integers and apply Nan
wordle_df["score"] = wordle_df["score"].apply(normalise_score)
wordle_df["score"] = wordle_df["score"].astype("Int64")

# pull in master spreadsheet for checking
clean_path = "../data/wordle_clean.csv"
wordle_clean = pd.read_csv(clean_path, parse_dates=["datetime", "date"])
wordle_clean["score"] = wordle_clean["score"].astype("Int64")

# clean database to add to master file
nov25_final = wordle_df[wordle_df["classification"].isin(["self_score", "self_fail"])].copy()

# make sure both have same columns
expected_cols = wordle_clean.columns.to_list()
nov25_final = nov25_final[expected_cols]

nov25_start = nov25_final["date"].min()
nov25_end = nov25_final["date"].max()

# original master but remove existing records for month to be added
wordle_clean_no_nov25 = wordle_clean[
    ~wordle_clean["date"].between(nov25_start, nov25_end)
    ]

# concatenate updated original file and new month data
updated_clean = pd.concat(
    [wordle_clean_no_nov25, nov25_final],
    ignore_index=True
)

#insurance on duplicated date entries
dupes = updated_clean.duplicated(subset=["date", "player"])

# print("Duplicates:", dupes.sum())

updated_clean.to_csv(clean_path, index=False)
print(f"Update has been run. Check file in {clean_path} to make sure updates are there.")
    


