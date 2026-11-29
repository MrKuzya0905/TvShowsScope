import pandas as pd

from app import create_app, db
from app.models import Series

from pathlib import Path


app = create_app()

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "processed" / "All_Streaming_Shows.csv"


def clean_value(value):
    if pd.isna(value):
        return None
    return value


def import_data():
    print("Завантаження CSV...")

    df = pd.read_csv(CSV_PATH)

    print(f"Знайдено записів: {len(df)}")

    with app.app_context():

        # Очищаємо старі записи перед повторним імпортом
        db.session.query(Series).delete()

        series_list = []

        for _, row in df.iterrows():

            seasons = clean_value(row["No of Seasons"])
            year = clean_value(row["Year Released"])

            series = Series(
                title=row["Series Title"],
                year_released=int(year) if year is not None else None,
                content_rating=clean_value(row["Content Rating"]),
                imdb_rating=clean_value(row["IMDB Rating"]),
                r_rating=clean_value(row["R Rating"]),
                genre=clean_value(row["Genre"]),
                description=clean_value(row["Description"]),
                seasons=int(seasons) if seasons is not None else None,
                streaming_platform=clean_value(
                    row["Streaming Platform"]
                )
            )

            series_list.append(series)

        db.session.add_all(series_list)
        db.session.commit()

        print("Імпорт завершено!")
        print(f"У базі даних: {Series.query.count()} серіалів")


if __name__ == "__main__":
    import_data()