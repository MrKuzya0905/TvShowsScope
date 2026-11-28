import kagglehub
import pandas as pd
import os
import shutil
from pathlib import Path


# =====================================
# 1. ЗАВАНТАЖЕННЯ ДАТАСЕТУ
# =====================================

def download_dataset():

    print("\nЗавантаження датасету...")

    path = kagglehub.dataset_download(
        "amritvirsinghx/web-series-ultimate-edition"
    )

    print("Датасет завантажено!")
    print("Шлях:", path)

    return Path(path)


# =====================================
# 2. ДОСЛІДЖЕННЯ ДАНИХ
# =====================================

def inspect_data(df, filename):

    print("\n" + "=" * 50)
    print("ДОСЛІДЖЕННЯ:", filename)
    print("=" * 50)

    print("\nРозмір таблиці:")
    print(df.shape)

    print("\nНазви колонок:")
    print(df.columns.tolist())

    print("\nПерші 5 записів:")
    print(df.head())

    print("\nТипи даних:")
    print(df.dtypes)

    print("\nПропущені значення:")
    print(df.isnull().sum())

    print("\nКількість дублікатів:")
    print(df.duplicated().sum())

    print("\nСтатистика:")
    print(df.describe(include="all"))


# =====================================
# 3. ОЧИЩЕННЯ ДАНИХ
# =====================================

def clean_data(df):

    df = df.copy()

    # Видаляємо повністю дубльовані рядки
    df = df.drop_duplicates()

    # Прибираємо пробіли в текстових колонках
    for column in df.select_dtypes(include="str").columns:
        df[column] = df[column].str.strip()

    # Замінюємо спеціальні позначення відсутніх даних
    df["Genre"] = df["Genre"].replace("-1", pd.NA)
    df["Description"] = df["Description"].replace("-1", pd.NA)
    df["R Rating"] = df["R Rating"].replace(-1, pd.NA)
    # Замінюємо некоректні значення на пропуски
    df.replace("-1", pd.NA, inplace=True)

    df["R Rating"] = pd.to_numeric(
        df["R Rating"], errors="coerce"
    ).astype("Float64")

    # Перетворюємо кількість сезонів на числовий тип
    df["No of Seasons"] = (
        df["No of Seasons"]
        .str.extract(r"(\d+)", expand=False)
    )
    df["No of Seasons"] = pd.to_numeric(
        df["No of Seasons"], errors="coerce"
    ).astype("Int64")

    # Очищення жанрів
    invalid_genres = [
        "Netflix",
        "Prime Video",
        "Free Services",
        "Hulu",
        "HBO MAX"
    ]

    def clean_genre(value):
        if pd.isna(value):
            return pd.NA

        genres = value.split(",")

        genres = [
            genre.strip()
            for genre in genres
            if not genre.strip().isdigit()
            and genre.strip().lower() not in [
                item.lower() for item in invalid_genres
            ]
        ]

        return ",".join(genres) if genres else pd.NA

    df["Genre"] = df["Genre"].apply(clean_genre)

    return df


# =====================================
# 4. ЗБЕРЕЖЕННЯ ДАНИХ
# =====================================

def save_data(df, filename):

    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    df.to_csv(output_path, index=False)

    print("\nОчищені дані збережено:", output_path)


# =====================================
# 5. ГОЛОВНА ФУНКЦІЯ
# =====================================

def main():

    dataset_path = download_dataset()

    # Створюємо папки
    raw_dir = Path("data/raw")
    raw_dir.mkdir(parents=True, exist_ok=True)

    # Знаходимо CSV-файли
    csv_files = list(dataset_path.rglob("*.csv"))

    if not csv_files:
        print("CSV-файлів не знайдено!")
        return

    print("\nЗнайдені файли:")

    for file in csv_files:
        print(file.name)

    # Копіюємо та обробляємо кожен файл
    for file in csv_files:

        raw_path = raw_dir / file.name
        shutil.copy2(file, raw_path)

        print("\nЗавантаження таблиці:", file.name)

        try:
            df = pd.read_csv(raw_path)

            # Дослідження
            inspect_data(df, file.name)

            # Очищення
            cleaned_df = clean_data(df)

            print("\nПІСЛЯ ОЧИЩЕННЯ:")
            print("Розмір:", cleaned_df.shape)

            print("\nТипи даних:")
            print(cleaned_df.dtypes)

            print("\nДублікати:")
            print(cleaned_df.duplicated().sum())

            print("\nПропущені значення:")
            print(cleaned_df.isnull().sum())

            print("\nПерші 5 записів:")
            print(cleaned_df.head())

            save_data(cleaned_df, file.name)

        except Exception as error:
            print("Помилка обробки файлу:", error)

    print("\nУсі файли оброблено!")


if __name__ == "__main__":
    main()