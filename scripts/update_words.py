import requests
import pandas as pd

csv_path="../data/wordle_answers.csv"

answers_url = "https://wordlehints.co.uk/wp-json/wordlehint/v1/answers"
r = requests.get(answers_url)
r.raise_for_status()
answers_json = r.json()

#new answers dataframe
answers_df = pd.DataFrame(answers_json["results"])

answers_df = answers_df[["date", "game", "answer"]]
answers_df["answer"] = answers_df["answer"].str.upper()
answers_df["date"] = pd.to_datetime(answers_df["date"])

# existing answers
existing_df = pd.read_csv(csv_path)
existing_df["date"] = pd.to_datetime(existing_df["date"])

# merge answers

combined_df = (
    pd.concat([existing_df, answers_df], ignore_index=True)
    .drop_duplicates(subset=["date"], keep="first")
    .sort_values("date")
)

combined_df.to_csv(csv_path, index=False)
