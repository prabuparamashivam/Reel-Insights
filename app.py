import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from pathlib import Path
from streamlit_option_menu import option_menu


# 1. HAMBURGER


st.set_page_config(
    page_title="Movie Insights",
    page_icon="🎬",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tmdb_movies.db"


def get_connection():
    """Create a connection to the SQLite database."""
    return sqlite3.connect(DB_PATH)


@st.cache_data
def load_filter_options():

    with get_connection() as conn:

        genres_df = pd.read_sql_query("""
            SELECT genre_name
            FROM genres
            ORDER BY genre_name
        """, conn)

        year_range = pd.read_sql_query("""
            SELECT
                MIN(CAST(strftime('%Y', release_date) AS INTEGER)) AS min_year,
                MAX(CAST(strftime('%Y', release_date) AS INTEGER)) AS max_year
            FROM movies
            WHERE release_date IS NOT NULL
        """, conn)

        languages_df = pd.read_sql_query("""
            SELECT DISTINCT original_language
            FROM movies
            WHERE original_language IS NOT NULL
            ORDER BY original_language
        """, conn)

    genres = genres_df["genre_name"].tolist()

    min_year = int(year_range["min_year"].iloc[0])
    max_year = int(year_range["max_year"].iloc[0])

    languages = languages_df["original_language"].tolist()

    return genres, min_year, max_year, languages


def initialize_filter_state(min_year, max_year):

    """Initialize default filter values."""

    if "selected_genres" not in st.session_state:
        st.session_state["selected_genres"] = []

    if "selected_years" not in st.session_state:
        st.session_state["selected_years"] = (min_year, max_year)

    if "selected_rating" not in st.session_state:
        st.session_state["selected_rating"] = 5.0

    if "selected_language" not in st.session_state:
        st.session_state["selected_language"] = "All Languages"


def build_filter_conditions():

    """
    Build reusable SQL conditions and parameters
    using the current Streamlit session state.
    """

    start_year, end_year = st.session_state["selected_years"]

    rating = st.session_state["selected_rating"]

    language = st.session_state["selected_language"]

    selected_genres = st.session_state["selected_genres"]

    params = [start_year, end_year, rating]

    language_condition = ""

    if language != "All Languages":

        language_condition = """
            AND m.original_language = ?
        """

        params.append(language)
    genre_condition = ""

    if selected_genres:

        placeholders = ",".join(["?"] * len(selected_genres))

        genre_condition = f"""
            AND m.movie_id IN (
                SELECT mg.movie_id
                FROM movie_genres AS mg
                JOIN genres AS g
                    ON mg.genre_id = g.genre_id
                WHERE g.genre_name IN ({placeholders})
            )
        """

        params.extend(selected_genres)

    return language_condition, genre_condition, params


def get_filtered_movies():

    """Retrieve movies based on the selected filters."""

    language_condition, genre_condition, params = build_filter_conditions()

    query = f"""
        SELECT *
        FROM movies AS m
        WHERE CAST(strftime('%Y', m.release_date) AS INTEGER)
            BETWEEN ? AND ?
        AND m.vote_average >= ?
        {language_condition}
        {genre_condition}
    """

    with get_connection() as conn:

        filtered_movies = pd.read_sql_query(
            query,
            conn,
            params=params
        )

    return filtered_movies


genres, min_year, max_year, languages = load_filter_options()

initialize_filter_state(min_year, max_year)


with st.sidebar:

    selected_page = option_menu(
        menu_title="Reel Insights",
        options=[
            "Home",
            "Filters",
            "Dashboard",
            "Query Explorer"
        ],
        icons=[
            "house",
            "sliders",
            "bar-chart",
            "search"
        ],
        menu_icon="film",
        default_index=0
    )



# 1 MAIN PAGE

if selected_page == "Home":

    st.title("Reel Insights")

    st.subheader("Exploring the Global Movie Industry")

    st.write("""
    Welcome to Reel Insights!

    This application explores the global movie industry using
    the TMDB movie dataset.

    Discover insights about:

    - Movie genres and release trends
    - Movie ratings and popularity
    - Budget, revenue and profitability
    - Actors and directors
    - Frequently used movie keywords

    Use the navigation menu to explore the different sections
    of the application.
    """)

    st.divider()

    st.subheader("Explore the Application")

    col1, col2, col3 = st.columns(3)

    col1.info(
        "**Filters**\n\n"
        "Filter movies by genre, release year, rating and language."
    )

    col2.info(
        "**Dashboard**\n\n"
        "Explore movie statistics, financial performance and charts."
    )

    col3.info(
        "**Query Explorer**\n\n"
        "Explore the database through 10 predefined SQL questions."
    )


# 2PAGE Filters


elif selected_page == "Filters":

    st.header("Movie Filters")

    st.write("""
    Select your preferences below to filter the movie dataset.
    The matching movie count will update based on your selections.
    """)

    st.divider()

    # Genre selection
    st.multiselect(
        "Select Genre",
        options=genres,
        key="selected_genres"
    )

    # Release year selection
    st.slider(
        "Select Release Year Range",
        min_value=min_year,
        max_value=max_year,
        key="selected_years"
    )

    # Minimum rating
    st.slider(
        "Minimum Movie Rating",
        min_value=0.0,
        max_value=10.0,
        value=5.0,
        step=0.5,
        key="selected_rating"
    )

    # Language selection
    st.selectbox(
        "Select Original Language",
        options=["All Languages"] + languages,
        key="selected_language"
    )

    st.divider()

    # Retrieve matching movie count
    language_condition, genre_condition, params = (
        build_filter_conditions()
    )

    count_query = f"""
        SELECT COUNT(DISTINCT m.movie_id) AS movies_count
        FROM movies AS m
        WHERE CAST(strftime('%Y', m.release_date) AS INTEGER)
            BETWEEN ? AND ?
        AND m.vote_average >= ?
        {language_condition}
        {genre_condition}
    """

    with get_connection() as conn:

        matching_movies = pd.read_sql_query(
            count_query,
            conn,
            params=params
        )

    movie_count = int(matching_movies.iloc[0]["movies_count"])

    st.metric(
        label="Matching Movies",
        value=f"{movie_count:,}"
    )

# 3 Dashboard

elif selected_page == "Dashboard":

    st.header("Movie Dashboard")

    st.write("""
    Explore key statistics and financial performance
    based on your selected movie filters.
    """)

    filtered_movies = get_filtered_movies()

    if filtered_movies.empty:

        st.warning(
            "No movies found for the selected filters. "
            "Please modify your filter selections."
        )

    else:

        # KPI CALCULATIONS

        total_movies = len(filtered_movies)

        average_rating = filtered_movies["vote_average"].mean()

        # Get filtered movie IDs
        movie_ids = filtered_movies["movie_id"].tolist()

        placeholders = ",".join(["?"] * len(movie_ids))

        with get_connection() as conn:

            # Total unique actors
            total_actors = pd.read_sql_query(f"""
                SELECT COUNT(DISTINCT person_id) AS total_actors
                FROM "cast"
                WHERE movie_id IN ({placeholders})
            """, conn, params=movie_ids).iloc[0, 0]

            # Total unique genres represented
            total_genres = pd.read_sql_query(f"""
                SELECT COUNT(DISTINCT genre_id) AS total_genres
                FROM movie_genres
                WHERE movie_id IN ({placeholders})
            """, conn, params=movie_ids).iloc[0, 0]

        # DISPLAY KPI

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Movies",
            f"{total_movies:,}"
        )

        col2.metric(
            "Total Genres",
            f"{total_genres:,}"
        )

        col3.metric(
            "Total Actors",
            f"{total_actors:,}"
        )

        col4.metric(
            "Average Rating",
            f"{average_rating:.2f}/10"
        )

        st.divider()

        #C1 TOP 10 HIGHEST-GROSSING MOVIES

        st.subheader("Top 10 Highest-Grossing Movies")

        top_movies = filtered_movies[
            filtered_movies["revenue"] > 0
        ].nlargest(10, "revenue")

        if not top_movies.empty:

            fig = px.bar(
                top_movies.sort_values("revenue"),
                x="revenue",
                y="title",
                orientation="h",
                title="Top 10 Highest-Grossing Movies",
                labels={
                    "revenue": "Revenue (USD)",
                    "title": "Movie"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No valid revenue records found.")

        # C2 GENRE DISTRIBUTION

        st.subheader("Movie Distribution by Genre")

        with get_connection() as conn:

            genre_distribution = pd.read_sql_query(f"""
                SELECT
                    g.genre_name,
                    COUNT(DISTINCT m.movie_id) AS movie_count
                FROM movies AS m
                JOIN movie_genres AS mg
                    ON m.movie_id = mg.movie_id
                JOIN genres AS g
                    ON mg.genre_id = g.genre_id
                WHERE m.movie_id IN ({placeholders})
                GROUP BY g.genre_name
                ORDER BY movie_count DESC
            """, conn, params=movie_ids)

        if not genre_distribution.empty:

            fig = px.bar(
                genre_distribution,
                x="genre_name",
                y="movie_count",
                title="Movie Distribution by Genre",
                labels={
                    "genre_name": "Genre",
                    "movie_count": "Number of Movies"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # C3  BUDGET VS REVENUE

        st.subheader("Movie Budget vs Revenue")

        financial_movies = filtered_movies[
            (filtered_movies["budget"] > 0) &
            (filtered_movies["revenue"] > 0)
        ].copy()

        if not financial_movies.empty:

            fig = px.scatter(
                financial_movies,
                x="budget",
                y="revenue",
                hover_name="title",
                hover_data=[
                    "vote_average",
                    "popularity"
                ],
                title="Movie Budget vs Revenue",
                labels={
                    "budget": "Budget (USD)",
                    "revenue": "Revenue (USD)"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "No movies with valid budget and revenue "
                "were found for the selected filters."
            )

        # DYNAMIC DASHBOARD INSIGHTS

        st.divider()

        st.subheader("Insights from Selected Movies")

        if not financial_movies.empty:

            financial_movies["profit"] = (
                financial_movies["revenue"] -
                financial_movies["budget"]
            )

            avg_budget = financial_movies["budget"].mean()

            avg_revenue = financial_movies["revenue"].mean()

            profitable_movies = (
                financial_movies["profit"] > 0
            ).sum()

            highest_movie = financial_movies.loc[
                financial_movies["revenue"].idxmax()
            ]

            st.write(f"""
            - Average movie budget: **${avg_budget:,.0f}**
            - Average movie revenue: **${avg_revenue:,.0f}**
            - Profitable movies: **{profitable_movies:,}**
            - Highest-grossing movie: **{highest_movie['title']}**
              (${highest_movie['revenue']:,.0f})
            """)

        else:

            st.info(
                "Financial insights are unavailable because "
                "there are no valid budget and revenue records."
            )

# P4 Query Explorer

elif selected_page == "Query Explorer":

    st.header("SQL Query Explorer")

    st.write("""
    Explore the movie database using predefined SQL queries.

    Select a question to view its SQL result, visualization
    and corresponding insight.
    """)

    st.divider()

    # QUERY OPTIONS


    query_options = [
        "Q1 - Action movies released after 2015",
        "Q2 - Top 10 highest-grossing movies with genres",
        "Q3 - Average budget and revenue by genre",
        "Q4 - Top 10 actors by movie count",
        "Q5 - Directors with more than 3 movies",
        "Q6 - Top 10 most frequently used keywords",
        "Q7 - High budget but low revenue movies",
        "Q8 - Actors who worked with Christopher Nolan",
        "Q9 - Highest-rated genre with at least 20 movies",
        "Q10 - Top 10 movies with the most keywords"
    ]

    selected_query_name = st.selectbox(
        "Select an SQL Question",
        options=query_options
    )


    with get_connection() as conn:

        match selected_query_name:

            case "Q1 - Action movies released after 2015":

                query_result = pd.read_sql_query("""
                    SELECT
                        CAST(strftime('%Y', m.release_date) AS INTEGER)
                            AS release_year,
                        COUNT(DISTINCT m.movie_id) AS movie_count
                    FROM movies AS m
                    JOIN movie_genres AS mg
                        ON m.movie_id = mg.movie_id
                    JOIN genres AS g
                        ON mg.genre_id = g.genre_id
                    WHERE g.genre_name = 'Action'
                    AND CAST(strftime('%Y', m.release_date) AS INTEGER) > 2015
                    GROUP BY release_year
                    ORDER BY release_year
                """, conn)

            case "Q2 - Top 10 highest-grossing movies with genres":

                query_result = pd.read_sql_query("""
                    WITH top_movies AS (
                        SELECT
                            movie_id,
                            title,
                            revenue
                        FROM movies
                        WHERE revenue > 0
                        ORDER BY revenue DESC
                        LIMIT 10
                    )
                    SELECT
                        tm.movie_id,
                        tm.title,
                        tm.revenue,
                        GROUP_CONCAT(g.genre_name, ', ') AS genres
                    FROM top_movies AS tm
                    LEFT JOIN movie_genres AS mg
                        ON tm.movie_id = mg.movie_id
                    LEFT JOIN genres AS g
                        ON mg.genre_id = g.genre_id
                    GROUP BY
                        tm.movie_id,
                        tm.title,
                        tm.revenue
                    ORDER BY tm.revenue DESC
                """, conn)

            case "Q3 - Average budget and revenue by genre":

                query_result = pd.read_sql_query("""
                    SELECT
                        g.genre_name,
                        ROUND(AVG(m.budget), 2) AS avg_budget,
                        ROUND(AVG(m.revenue), 2) AS avg_revenue
                    FROM movies AS m
                    JOIN movie_genres AS mg
                        ON m.movie_id = mg.movie_id
                    JOIN genres AS g
                        ON mg.genre_id = g.genre_id
                    GROUP BY g.genre_name
                    ORDER BY avg_revenue DESC
                """, conn)

            case "Q4 - Top 10 actors by movie count":

                query_result = pd.read_sql_query("""
                    SELECT
                        actor_name,
                        COUNT(DISTINCT movie_id) AS movie_count
                    FROM "cast"
                    GROUP BY person_id, actor_name
                    ORDER BY movie_count DESC
                    LIMIT 10
                """, conn)

            case "Q5 - Directors with more than 3 movies":

                query_result = pd.read_sql_query("""
                    SELECT
                        person_name AS director_name,
                        COUNT(DISTINCT movie_id) AS movie_count
                    FROM crew
                    WHERE job = 'Director'
                    GROUP BY person_id, person_name
                    HAVING COUNT(DISTINCT movie_id) > 3
                    ORDER BY movie_count DESC
                """, conn)

            case "Q6 - Top 10 most frequently used keywords":

                query_result = pd.read_sql_query("""
                    SELECT
                        keyword_name,
                        COUNT(*) AS keyword_count
                    FROM movie_keywords
                    GROUP BY keyword_id, keyword_name
                    ORDER BY keyword_count DESC
                    LIMIT 10
                """, conn)

            case "Q7 - High budget but low revenue movies":

                query_result = pd.read_sql_query("""
                    SELECT
                        movie_id,
                        title,
                        budget,
                        revenue
                    FROM movies
                    WHERE budget > (
                        SELECT AVG(budget)
                        FROM movies
                    )
                    AND revenue < (
                        SELECT AVG(revenue)
                        FROM movies
                    )
                    AND revenue > 0
                    ORDER BY budget DESC
                """, conn)

            case "Q8 - Actors who worked with Christopher Nolan":

                query_result = pd.read_sql_query("""
                    SELECT
                        c.actor_name,
                        COUNT(DISTINCT c.movie_id) AS movie_count
                    FROM "cast" AS c
                    JOIN crew AS cr
                        ON c.movie_id = cr.movie_id
                    WHERE cr.person_name = 'Christopher Nolan'
                    AND cr.job = 'Director'
                    GROUP BY c.person_id, c.actor_name
                    ORDER BY movie_count DESC, c.actor_name
                """, conn)

            case "Q9 - Highest-rated genre with at least 20 movies":

                query_result = pd.read_sql_query("""
                    SELECT
                        g.genre_name,
                        ROUND(AVG(m.vote_average), 2) AS avg_rating,
                        COUNT(DISTINCT m.movie_id) AS movie_count
                    FROM movies AS m
                    JOIN movie_genres AS mg
                        ON m.movie_id = mg.movie_id
                    JOIN genres AS g
                        ON mg.genre_id = g.genre_id
                    GROUP BY g.genre_name
                    HAVING COUNT(DISTINCT m.movie_id) >= 20
                    ORDER BY avg_rating DESC
                    LIMIT 1
                """, conn)

            case "Q10 - Top 10 movies with the most keywords":

                query_result = pd.read_sql_query("""
                    SELECT
                        m.title,
                        COUNT(mk.keyword_id) AS keyword_count
                    FROM movies AS m
                    JOIN movie_keywords AS mk
                        ON m.movie_id = mk.movie_id
                    GROUP BY m.movie_id, m.title
                    ORDER BY keyword_count DESC
                    LIMIT 10
                """, conn)

            case _:

                query_result = pd.DataFrame()


    st.subheader("Query Results")

    st.dataframe(
        query_result,
        use_container_width=True
    )

    st.write(
        "Total Records:",
        len(query_result)
    )

    # VISUALIZATION

    st.subheader("Query Visualization")

    fig = None

    match selected_query_name:

        case "Q1 - Action movies released after 2015":

            fig = px.bar(
                query_result,
                x="release_year",
                y="movie_count",
                title="Action Movies Released After 2015",
                labels={
                    "release_year": "Release Year",
                    "movie_count": "Number of Movies"
                }
            )

        case "Q2 - Top 10 highest-grossing movies with genres":

            fig = px.bar(
                query_result,
                x="revenue",
                y="title",
                orientation="h",
                hover_data=["genres"],
                title="Top 10 Highest-Grossing Movies",
                labels={
                    "revenue": "Revenue (USD)",
                    "title": "Movie"
                }
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

        case "Q3 - Average budget and revenue by genre":

            fig = px.bar(
                query_result,
                x="genre_name",
                y=["avg_budget", "avg_revenue"],
                barmode="group",
                title="Average Budget vs Revenue by Genre",
                labels={
                    "value": "Amount (USD)",
                    "genre_name": "Genre",
                    "variable": "Financial Metric"
                }
            )

            fig.update_layout(
                yaxis_tickformat="~s",
                legend_title_text="Financial Metric"
            )

        case "Q4 - Top 10 actors by movie count":

            fig = px.bar(
                query_result,
                x="movie_count",
                y="actor_name",
                orientation="h",
                title="Top 10 Actors by Movie Count",
                labels={
                    "movie_count": "Number of Movies",
                    "actor_name": "Actor"
                }
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

        case "Q5 - Directors with more than 3 movies":

            fig = px.bar(
                query_result.head(10),
                x="movie_count",
                y="director_name",
                orientation="h",
                title="Top Directors by Number of Movies",
                labels={
                    "movie_count": "Number of Movies",
                    "director_name": "Director"
                }
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

        case "Q6 - Top 10 keywords":

            fig = px.bar(
                query_result,
                x="keyword_count",
                y="keyword_name",
                orientation="h",
                title="Top 10 Most Frequently Used Keywords",
                labels={
                    "keyword_count": "Frequency",
                    "keyword_name": "Keyword"
                }
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

        case "Q7 - High budget but low revenue movies":

            fig = px.scatter(
                query_result,
                x="budget",
                y="revenue",
                hover_name="title",
                title="High Budget vs Low Revenue Movies",
                labels={
                    "budget": "Budget (USD)",
                    "revenue": "Revenue (USD)"
                }
            )

        case "Q8 - Actors who worked with Christopher Nolan":

            fig = px.bar(
                query_result.head(10),
                x="movie_count",
                y="actor_name",
                orientation="h",
                title="Actors in Christopher Nolan Movies",
                labels={
                    "movie_count": "Number of Nolan Movies",
                    "actor_name": "Actor"
                }
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

        case "Q9 - Highest-rated genre with at least 20 movies":

            fig = px.bar(
                query_result,
                x="genre_name",
                y="avg_rating",
                text="avg_rating",
                title="Highest-Rated Genre",
                labels={
                    "genre_name": "Genre",
                    "avg_rating": "Average Rating"
                }
            )

        case "Q10 - Top 10 movies with the most keywords":

            fig = px.bar(
                query_result,
                x="keyword_count",
                y="title",
                orientation="h",
                title="Top 10 Movies by Keyword Count",
                labels={
                    "keyword_count": "Number of Keywords",
                    "title": "Movie"
                }
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

    if fig is not None and not query_result.empty:

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    #insights

    st.divider()

    st.subheader("Query Insights")

    match selected_query_name:

        case "Q1 - Action movies released after 2015":

            total = query_result["movie_count"].sum()

            st.info(
                f"The dataset contains {total:,} Action movies "
                "released after 2015."
            )

        case "Q2 - Top 10 highest-grossing movies with genres":

            if not query_result.empty:

                top_movie = query_result.iloc[0]

                st.info(
                    f"{top_movie['title']} is the highest-grossing "
                    f"movie in this result, with revenue of "
                    f"${top_movie['revenue']:,.0f}."
                )

        case "Q3 - Average budget and revenue by genre":

            if not query_result.empty:

                top_genre = query_result.iloc[0]

                st.info(
                    f"{top_genre['genre_name']} has the highest "
                    "average revenue among the genres."
                )

        case "Q4 - Top 10 actors by movie count":

            if not query_result.empty:

                top_actor = query_result.iloc[0]

                st.info(
                    f"{top_actor['actor_name']} appears in the most "
                    "movies among the top 10 actors."
                )

        case "Q5 - Directors with more than 3 movies":

            st.info(
                f"{len(query_result):,} directors have directed "
                "more than 3 movies."
            )

        case "Q6 - Top 10 most frequently used keywords":

            if not query_result.empty:

                top_keyword = query_result.iloc[0]

                st.info(
                    f"'{top_keyword['keyword_name']}' is the most "
                    "frequently used keyword."
                )

        case "Q7 - High budget but low revenue movies":

            st.info(
                f"{len(query_result):,} movies have a budget above "
                "the overall average but revenue below the overall average."
            )

        case "Q8 - Actors who worked with Christopher Nolan":

            st.info(
                f"{len(query_result):,} actors appeared in movies "
                "directed by Christopher Nolan."
            )

        case "Q9 - Highest-rated genre with at least 20 movies":

            if not query_result.empty:

                top_genre = query_result.iloc[0]

                st.info(
                    f"{top_genre['genre_name']} has the highest "
                    f"average rating of {top_genre['avg_rating']} "
                    f"across {top_genre['movie_count']} movies."
                )

        case "Q10 - Top 10 movies with the most keywords":

            if not query_result.empty:

                top_movie = query_result.iloc[0]

                st.info(
                    f"{top_movie['title']} has the highest keyword "
                    f"count with {top_movie['keyword_count']} keywords."
                )