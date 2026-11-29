from flask import Blueprint, render_template, request, abort, redirect, url_for, flash, session
from sqlalchemy import func, distinct
from collections import Counter

from app import db
from app.models import Series, User

import plotly.express as px
import plotly.utils
import json


main = Blueprint("__main__", __name__)


@main.route("/")
def dashboard():

    # ==================================
    # 1. ЗАГАЛЬНА СТАТИСТИКА
    # ==================================

    total_series = db.session.query(
        func.count(Series.id)
    ).scalar()

    avg_rating = db.session.query(
        func.avg(Series.imdb_rating)
    ).scalar()

    avg_seasons = db.session.query(
        func.avg(Series.seasons)
    ).scalar()

    latest_year = db.session.query(
        func.max(Series.year_released)
    ).scalar()

    # Отримуємо всі записи
    series = Series.query.all()

    # ==================================
    # 2. ТОП-10 ЖАНРІВ
    # ==================================

    genre_counter = Counter()

    for item in series:
        if item.genre:
            for genre in item.genre.split(","):
                genre_counter[genre.strip()] += 1

    top_genres = genre_counter.most_common(10)

    genre_fig = px.bar(
        x=[item[1] for item in top_genres],
        y=[item[0] for item in top_genres],
        orientation="h",
        title="Top 10 Genres",
        labels={
            "x": "Number of Shows",
            "y": "Genre"
        },
        template="plotly_dark"
    )

    genre_fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="#1b1c25",
        plot_bgcolor="#1b1c25",
        font_color="#f1f1f5"
    )

    # ==================================
    # 3. ШОУ ЗА РОКАМИ
    # ==================================

    year_data = (
        db.session.query(
            Series.year_released,
            func.count(Series.id)
        )
        .filter(Series.year_released.isnot(None))
        .group_by(Series.year_released)
        .order_by(Series.year_released)
        .all()
    )

    year_fig = px.line(
        x=[item[0] for item in year_data],
        y=[item[1] for item in year_data],
        title="Shows Released by Year",
        labels={
            "x": "Year",
            "y": "Number of Shows"
        },
        template="plotly_dark"
    )

    year_fig.update_layout(
        paper_bgcolor="#1b1c25",
        plot_bgcolor="#1b1c25",
        font_color="#f1f1f5"
    )

    # ==================================
    # 4. ТОП-10 ПЛАТФОРМ
    # ==================================

    platform_counter = Counter()

    for item in series:
        if item.streaming_platform:
            for platform in item.streaming_platform.split(","):
                platform_counter[platform.strip()] += 1

    top_platforms = platform_counter.most_common(10)

    platform_fig = px.bar(
        x=[item[0] for item in top_platforms],
        y=[item[1] for item in top_platforms],
        title="Top 10 Streaming Platforms",
        labels={
            "x": "Platform",
            "y": "Number of Shows"
        },
        template="plotly_dark"
    )

    platform_fig.update_layout(
        paper_bgcolor="#1b1c25",
        plot_bgcolor="#1b1c25",
        font_color="#f1f1f5"
    )

    # ==================================
    # 5. РОЗПОДІЛ IMDb
    # ==================================

    ratings = [
        item.imdb_rating
        for item in series
        if item.imdb_rating is not None
    ]

    rating_fig = px.histogram(
        x=ratings,
        nbins=20,
        title="IMDb Rating Distribution",
        labels={
            "x": "IMDb Rating",
            "y": "Number of Shows"
        },
        template="plotly_dark"
    )

    rating_fig.update_layout(
        paper_bgcolor="#1b1c25",
        plot_bgcolor="#1b1c25",
        font_color="#f1f1f5"
    )

    # ==================================
    # 6. ПЕРЕДАЧА ГРАФІКІВ У HTML
    # ==================================

    graphs = {
        "genres": json.dumps(
            genre_fig,
            cls=plotly.utils.PlotlyJSONEncoder
        ),
        "years": json.dumps(
            year_fig,
            cls=plotly.utils.PlotlyJSONEncoder
        ),
        "platforms": json.dumps(
            platform_fig,
            cls=plotly.utils.PlotlyJSONEncoder
        ),
        "ratings": json.dumps(
            rating_fig,
            cls=plotly.utils.PlotlyJSONEncoder
        )
    }

    # ==================================
    # 7. ПОВЕРНЕННЯ DASHBOARD
    # ==================================

    return render_template(
        "dashboard.html",
        total_series=total_series or 0,
        avg_rating=round(avg_rating, 2) if avg_rating else 0,
        avg_seasons=round(avg_seasons, 2) if avg_seasons else 0,
        latest_year=latest_year or "—",
        graphs=graphs
    )

@main.route("/shows")
def shows():

    search = request.args.get("search", "").strip()
    selected_genre = request.args.get("genre", "")
    selected_platform = request.args.get("platform", "")
    selected_year = request.args.get("year", "")

    query = Series.query

    # Пошук за назвою
    if search:
        query = query.filter(
            Series.title.ilike(f"%{search}%")
        )

    # Фільтр за жанром
    if selected_genre:
        query = query.filter(
            Series.genre.ilike(f"%{selected_genre}%")
        )

    # Фільтр за платформою
    if selected_platform:
        query = query.filter(
            Series.streaming_platform.ilike(
                f"%{selected_platform}%"
            )
        )

    # Фільтр за роком
    if selected_year:
        query = query.filter(
            Series.year_released == int(selected_year)
        )

    # Список жанрів
    genre_values = [
        genre.strip()
        for item in Series.query.with_entities(Series.genre).all()
        if item.genre
        for genre in item.genre.split(",")
        if genre.strip()
    ]

    genres = sorted(set(genre_values))

    # Список платформ
    platform_values = [
        platform.strip()
        for item in Series.query.with_entities(
            Series.streaming_platform
        ).all()
        if item.streaming_platform
        for platform in item.streaming_platform.split(",")
        if platform.strip()
    ]

    platforms = sorted(set(platform_values))

    # Список років
    years = [
        item[0]
        for item in db.session.query(
            distinct(Series.year_released)
        )
        .filter(Series.year_released.isnot(None))
        .order_by(Series.year_released.desc())
        .all()
    ]

    # Пагінація
    page = request.args.get("page", 1, type=int)

    pagination = query.order_by(
        Series.title.asc()
    ).paginate(
        page=page,
        per_page=20,
        error_out=False
    )

    return render_template(
        "shows.html",
        shows=pagination.items,
        pagination=pagination,
        search=search,
        genres=genres,
        platforms=platforms,
        years=years,
        selected_genre=selected_genre,
        selected_platform=selected_platform,
        selected_year=selected_year
    )

@main.route("/shows/<int:show_id>")
def show_details(show_id):

    show = db.session.get(Series, show_id)

    if show is None:
        abort(404)

    return render_template(
        "show_details.html",
        show=show
    )

@main.route("/genres")
def genres():

    # Отримуємо жанри з бази даних
    genre_values = Series.query.with_entities(
        Series.genre
    ).all()

    genre_counter = Counter()

    for item in genre_values:
        if item.genre:
            for genre in item.genre.split(","):
                genre = genre.strip()

                if genre:
                    genre_counter[genre] += 1

    genre_data = genre_counter.most_common()

    # Графік жанрів
    fig = px.bar(
        x=[item[1] for item in genre_data],
        y=[item[0] for item in genre_data],
        orientation="h",
        title="Shows by Genre",
        labels={
            "x": "Number of Shows",
            "y": "Genre"
        },
        template="plotly_dark"
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="#1b1c25",
        plot_bgcolor="#1b1c25",
        font_color="#f1f1f5"
    )

    chart = json.dumps(
        fig,
        cls=plotly.utils.PlotlyJSONEncoder
    )

    return render_template(
        "genres.html",
        genre_data=genre_data,
        total_genres=len(genre_data),
        total_assignments=sum(genre_counter.values()),
        chart=chart
    )

@main.route("/platforms")
def platforms():

    # Отримуємо дані про платформи
    shows = Series.query.with_entities(
        Series.streaming_platform
    ).all()

    platform_counter = Counter()

    for item in shows:
        if item.streaming_platform:
            for platform in item.streaming_platform.split(","):
                platform = platform.strip()

                if platform:
                    platform_counter[platform] += 1

    # Сортуємо платформи за кількістю шоу
    platform_data = platform_counter.most_common()

    total_platforms = len(platform_data)
    total_assignments = sum(platform_counter.values())

    most_popular = (
        platform_data[0][0] if platform_data else "—"
    )

    # Створюємо графік
    fig = px.bar(
        x=[item[1] for item in platform_data],
        y=[item[0] for item in platform_data],
        orientation="h",
        title="Shows by Streaming Platform",
        labels={
            "x": "Number of Shows",
            "y": "Platform"
        },
        template="plotly_dark"
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        paper_bgcolor="#1b1c25",
        plot_bgcolor="#1b1c25",
        font_color="#f1f1f5"
    )

    chart = json.dumps(
        fig,
        cls=plotly.utils.PlotlyJSONEncoder
    )

    return render_template(
        "platforms.html",
        platform_data=platform_data,
        total_platforms=total_platforms,
        total_assignments=total_assignments,
        most_popular=most_popular,
        chart=chart
    )

@main.route("/about")
def about():
    return render_template("about.html")

# ==============================
# REGISTRATION
# ==============================

@main.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("Please fill in all fields.", "error")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")

        elif password != confirm_password:
            flash("Passwords do not match.", "error")

        elif User.query.filter_by(username=username).first():
            flash("Username is already taken.", "error")

        elif User.query.filter_by(email=email).first():
            flash("Email is already registered.", "error")

        else:
            user = User(
                username=username,
                email=email
            )

            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            session["user_id"] = user.id
            session["username"] = user.username

            flash("Account created successfully!", "success")
            return redirect(url_for("__main__.dashboard"))

    return render_template("register.html")


# ==============================
# LOGIN
# ==============================

@main.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        identifier = request.form.get("identifier", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter(
            (User.username == identifier) |
            (User.email == identifier.lower())
        ).first()

        if user and user.check_password(password):
            session["user_id"] = user.id
            session["username"] = user.username

            flash("Welcome back!", "success")
            return redirect(url_for("__main__.dashboard"))

        flash("Invalid username, email or password.", "error")

    return render_template("login.html")


# ==============================
# LOGOUT
# ==============================

@main.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("__main__.dashboard"))