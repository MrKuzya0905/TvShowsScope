import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path


# Шляхи до файлів
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "All_Streaming_Shows.csv"

RESULTS_DIR = BASE_DIR / "analysis" / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# 1. Завантаження даних
def load_data():
    print("Завантаження очищених даних...")

    df = pd.read_csv(DATA_PATH)

    print("Дані успішно завантажено!")
    print("Розмір таблиці:", df.shape)

    return df


# 2. Загальна статистика
def general_analysis(df):
    print("\n" + "=" * 50)
    print("ЗАГАЛЬНА АНАЛІТИКА")
    print("=" * 50)

    print("Кількість серіалів:", len(df))

    ratings = df["IMDB Rating"].dropna().to_numpy()

    print("Середній рейтинг IMDb:", round(np.mean(ratings), 2))
    print("Медіанний рейтинг IMDb:", round(np.median(ratings), 2))

    print("Найстаріший рік:", df["Year Released"].min())
    print("Найновіший рік:", df["Year Released"].max())

    print("Середня кількість сезонів:",
          round(df["No of Seasons"].mean(), 2))


# 3. Аналіз жанрів
def analyze_genres(df):
    print("\n" + "=" * 50)
    print("АНАЛІЗ ЖАНРІВ")
    print("=" * 50)

    genres = (
        df["Genre"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
    )

    genre_counts = genres[genres != ""].value_counts()

    print("\nТоп-10 жанрів:")
    print(genre_counts.head(10))

    fig = px.bar(
        x=genre_counts.head(10).index,
        y=genre_counts.head(10).values,
        title="Топ-10 найпопулярніших жанрів",
        labels={
            "x": "Жанр",
            "y": "Кількість серіалів"
        }
    )

    fig.write_html(RESULTS_DIR / "top_genres.html")


# 4. Аналіз років випуску
def analyze_years(df):
    print("\n" + "=" * 50)
    print("АНАЛІЗ РОКІВ ВИПУСКУ")
    print("=" * 50)

    year_counts = df["Year Released"].value_counts().sort_index()

    print("\nКількість серіалів за роками:")
    print(year_counts)

    fig = px.line(
        x=year_counts.index,
        y=year_counts.values,
        title="Кількість серіалів за роками",
        labels={
            "x": "Рік випуску",
            "y": "Кількість серіалів"
        },
        markers=True
    )

    fig.write_html(RESULTS_DIR / "series_by_year.html")


# 5. Аналіз стримінгових платформ
def analyze_platforms(df):
    print("\n" + "=" * 50)
    print("АНАЛІЗ ПЛАТФОРМ")
    print("=" * 50)

    platforms = (
        df["Streaming Platform"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
    )

    platform_counts = platforms[platforms != ""].value_counts()

    print("\nТоп-10 платформ:")
    print(platform_counts.head(10))

    fig = px.bar(
        x=platform_counts.head(10).index,
        y=platform_counts.head(10).values,
        title="Топ-10 стримінгових платформ",
        labels={
            "x": "Платформа",
            "y": "Кількість серіалів"
        }
    )

    fig.write_html(RESULTS_DIR / "top_platforms.html")


# 6. Аналіз рейтингів
def analyze_ratings(df):
    print("\n" + "=" * 50)
    print("АНАЛІЗ РЕЙТИНГІВ")
    print("=" * 50)

    ratings = df.dropna(subset=["IMDB Rating"])

    top_series = ratings.sort_values(
        by="IMDB Rating",
        ascending=False
    ).head(10)

    print("\nТоп-10 серіалів за IMDb:")
    print(
        top_series[["Series Title", "IMDB Rating"]]
        .to_string(index=False)
    )

    fig = px.histogram(
        ratings,
        x="IMDB Rating",
        nbins=20,
        title="Розподіл рейтингів IMDb",
        labels={"IMDB Rating": "Рейтинг IMDb"}
    )

    fig.write_html(RESULTS_DIR / "rating_distribution.html")

def check_anomalies(df):
    print("\n" + "=" * 50)
    print("ПЕРЕВІРКА АНОМАЛІЙ")
    print("=" * 50)

    # Розділяємо жанри на окремі значення
    genres = (
        df["Genre"]
        .dropna()
        .str.split(",")
        .explode()
        .str.strip()
    )

    # Знаходимо роки та назви платформ серед жанрів
    suspicious_genres = genres[
        genres.str.fullmatch(
            r"\d{4}|Prime Video|Netflix|Hulu|Free Services|HBO MAX",
            case=False,
            na=False
        )
    ]

    print("\nПідозрілі елементи жанрів:")
    print(suspicious_genres.value_counts())

    # Показуємо повні записи з підозрілими жанрами
    suspicious_rows = df[
        df["Genre"].str.contains(
            r"\b(?:19|20)\d{2}\b|Prime Video|Netflix|Hulu|Free Services|HBO MAX",
            case=False,
            na=False,
            regex=True
        )
    ]

    print("\nЗаписи з підозрілими жанрами:")
    print(
        suspicious_rows[
            ["Series Title", "Year Released", "Genre",
             "Streaming Platform"]
        ].head(30).to_string(index=False)
    )

    # Перевіряємо відсутні платформи
    print("\nКількість відсутніх платформ:")
    print(df["Streaming Platform"].isna().sum())

    # Перевіряємо ранні роки
    print("\nСеріали до 1950 року:")
    old_series = df[df["Year Released"] < 1950]

    print(
        old_series[
            ["Series Title", "Year Released", "Genre"]
        ].to_string(index=False)
    )

    # Перевіряємо діапазон рейтингів
    print("\nДіапазон IMDb:")
    print(df["IMDB Rating"].describe())

    print("\nПідозрілі роки випуску:")

    suspicious_years = df[
        df["Year Released"] < 1920
    ]

    print(
        suspicious_years[
            ["Series Title", "Year Released", "Genre",
            "Streaming Platform"]
        ].to_string(index=False)
    )

    print("\nПеревірка кількості сезонів:")

    print("Пропущені значення:")
    print(df["No of Seasons"].isna().sum())

    print("\nРозподіл сезонів:")
    print(df["No of Seasons"].value_counts().sort_index())

    print("\nНекоректні значення:")
    print(df[
        (df["No of Seasons"] <= 0) |
        (df["No of Seasons"] > 100)
    ][["Series Title", "No of Seasons"]])

# Головна функція
def main():
    df = load_data()

    general_analysis(df)
    analyze_genres(df)
    analyze_years(df)
    analyze_platforms(df)
    analyze_ratings(df)
    check_anomalies(df)

    print("\n" + "=" * 50)
    print("АНАЛІЗ ЗАВЕРШЕНО!")
    print("Графіки збережено у:", RESULTS_DIR)
    print("=" * 50)


if __name__ == "__main__":
    main()