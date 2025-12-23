import pandas as pd

url = "https://wordlehints.co.uk/wordle-past-answers/"
tables = pd.read_html(url)

df = next(t for t in tables if "Wordle #" in t.columns)

df = df.rename(columns={
    "Date (yyyy-mm-dd), (Day)": "date",
    "Wordle #": "game",
    "Answer": "answer"
})

df["date"] = df["date"].str[0:10]
df["date"] = pd.to_datetime(df["date"]).dt.date
df["answer"] = df["answer"].str.upper()

# cleaning
df = df.drop_duplicates(subset="game")
df = df.sort_values("game").reset_index(drop=True)

# saving
df.to_csv("../data/wordle_answers.csv", index=False)