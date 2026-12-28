# 🎬 Reel Insights – TMDB Movie Analytics

### An End-to-End Exploratory Data Analysis of the Global Movie Industry

## 📌 Project Overview

Reel Insights is an end-to-end data analytics project that explores the global movie industry using the TMDB movie dataset.

The project focuses on understanding movie trends, audience preferences, genre distributions, financial performance, and the relationship between different movie attributes.

Using Python, Pandas, SQL, data visualization, and Streamlit, this project transforms raw movie datasets into meaningful insights through exploratory analysis and an interactive dashboard.

## 🎯 Project Objectives

- Explore and understand the global movie dataset.
- Clean and preprocess multiple relational datasets.
- Analyze movie trends using SQL and Pandas.
- Identify patterns in movie budgets, revenue, popularity, and ratings.
- Understand genre distribution and audience preferences.
- Analyze actors, directors, and frequently used movie keywords.
- Develop interactive visualizations and a Streamlit dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and exploratory analysis |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| SQL | Relational database analysis |
| SQLite | Database management |
| Plotly | Interactive visualizations |
| Streamlit | Interactive web application |
| Jupyter Notebook / Google Colab | Development environment |
| Git & GitHub | Version control and project hosting |

## 📂 Project Structure

```text
Reel-Insights/
│
├── data/
│   ├── cleaned/
│   │   ├── movies_cleaned.csv
│   │   ├── genres_cleaned.csv
│   │   ├── movie_genres_cleaned.csv
│   │   ├── cast_cleaned.csv
│   │   ├── crew_cleaned.csv
│   │   └── movie_keywords_cleaned.csv
│   │
│   ├── movies.csv
│   ├── genres.csv
│   ├── movie_genres.csv
│   ├── cast.csv
│   ├── crew.csv
│   └── movie_keywords.csv
│
├── notebooks/
│   ├── 02_sql_analysis.ipynb
│   ├── 03_pandas_analysis.ipynb
│   ├── 04_visualizations.ipynb
│   ├── 05_streamlit_app.ipynb
│   ├── Data_cleaning.ipynb
│   ├── cast_cleaning.ipynb
│   ├── crew_cleaning.ipynb
│   ├── genres_cleaning.ipynb
│   ├── movie_genres_cleaning.ipynb
│   └── movie_keywords_cleaning.ipynb
│
├── app.py
├── tmdb_movies.db
├── requirements.txt
└── README.md
```

## 📊 Dataset Description

The project uses six relational CSV datasets:

| Dataset | Description |
|---|---|
| movies.csv | Movie details including title, release date, budget, revenue, popularity, and ratings |
| genres.csv | Movie genre information |
| movie_genres.csv | Mapping between movies and genres |
| cast.csv | Cast members and their character information |
| crew.csv | Crew members, including directors and other production roles |
| movie_keywords.csv | Keywords associated with individual movies |

### Dataset Summary After Cleaning

| Dataset | Records |
|---|---:|
| Movies | 2,503 |
| Genres | 19 |
| Movie-Genre Relationships | 6,878 |
| Cast | 24,902 |
| Crew | 7,289 |
| Movie Keywords | 41,681 |

## 🧹 Data Cleaning and Preprocessing

The six datasets were independently cleaned and validated.

Key activities included:

- Standardizing column names.
- Cleaning text columns and removing unnecessary whitespace.
- Identifying and removing duplicate records.
- Converting release dates into appropriate date formats.
- Validating numerical columns and data types.
- Identifying missing and zero-valued budget and revenue records.
- Validating relationships between movie IDs, genre IDs, and other reference fields.
- Checking duplicate relationships and inconsistent keyword mappings.

**Important:** Zero-valued budget and revenue records were retained because they represent unavailable financial information rather than necessarily indicating actual zero expenditure or earnings. Such records were excluded from relevant financial calculations.

## 🔍 SQL Analysis

SQLite was used to perform relational database analysis.

The project addresses 10 business-oriented SQL questions:

1. Identify Action movies released after 2015.
2. Find the top 10 highest-grossing movies along with their genres.
3. Calculate average budget and revenue for each genre.
4. Identify the top 10 actors by movie count.
5. Find directors who have directed more than three movies.
6. Identify the 10 most frequently used movie keywords.
7. Find movies with above-average budgets but below-average revenue.
8. Identify actors who appeared in movies directed by Christopher Nolan.
9. Find the highest-rated genre among genres with at least 20 movies.
10. Identify the top 10 movies with the highest number of keywords.

## 🐼 Pandas Exploratory Data Analysis

Pandas was used to perform 10 exploratory analyses:

1. Dataset overview and unique entity counts.
2. Missing and zero-valued budget and revenue analysis.
3. Movie profit and Return on Investment (ROI) calculations.
4. Top movies by ROI.
5. Movie release trends over the years.
6. Runtime outlier detection using the IQR method.
7. Genre-wise popularity analysis.
8. Actor performance based on movie appearances and ratings.
9. Duplicate movie title analysis.
10. Relationship between movie popularity and vote count.

## 📈 Data Visualizations

Ten visualizations were developed to understand different aspects of the movie industry.

| No. | Visualization | Purpose |
|---|---|---|
| 1 | Movie Budget Distribution | Understand production budget distribution |
| 2 | Runtime Distribution | Identify typical movie runtimes and outliers |
| 3 | Vote Average Distribution | Understand audience rating patterns |
| 4 | Movies per Genre | Compare genre representation |
| 5 | Budget vs Revenue | Explore financial relationships |
| 6 | Popularity vs Vote Count | Examine popularity and audience engagement |
| 7 | Average Rating by Genre | Compare audience ratings across genres |
| 8 | Movies Released per Year | Identify historical release trends |
| 9 | Correlation Heatmap | Understand relationships between numerical variables |
| 10 | Pairplot by Primary Genre | Explore relationships between multiple movie attributes |

## 🌐 Streamlit Application – Reel Insights

An interactive Streamlit application was developed to explore the movie database through a user-friendly interface.

### Application Features

**1. Home**
- Project introduction.
- Overview of available application features.

**2. Filters**
- Filter movies by genre.
- Select release year range.
- Set minimum movie rating.
- Filter by original language.
- Display the matching movie count dynamically.

**3. Dashboard**
- Total movies.
- Total genres represented.
- Total unique actors.
- Average movie rating.
- Top 10 highest-grossing movies.
- Genre distribution.
- Movie budget versus revenue scatter plot.
- Dynamic financial insights based on selected filters.

**4. Query Explorer**
- Explore 10 predefined SQL questions.
- Display SQL query results.
- Generate interactive visualizations.
- Display insights based on query results.

## ⚙️ Installation and Execution

### Prerequisites

- Python 3.10 or later.
- pip package manager.

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

### 2. Navigate to the Project Directory

```bash
cd Reel-Insights
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Application

```bash
streamlit run app.py
```

The application will be available at:

```text
http://localhost:8501
```

**Note:** Ensure that `tmdb_movies.db` is present in the project root directory alongside `app.py`.

## 💡 Key Findings and Insights

1. **Movie Budget Distribution:** Most movies have relatively low production budgets, while a small number of movies have exceptionally high budgets, resulting in a strongly right-skewed distribution.

2. **Financial Performance:** Among the 2,370 movies with valid budget and revenue records, 2,178 were profitable, while 192 generated losses.

3. **Genre Distribution:** Drama is the most represented genre in the dataset, followed by Action and Comedy.

4. **Budget and Revenue Relationship:** Movie budget and revenue have a positive correlation of approximately 0.68, indicating that higher production budgets generally accompany higher revenues.

5. **Audience Engagement:** Movie popularity and vote count have a moderate positive correlation of approximately 0.36, suggesting that more popular movies generally receive more audience votes.

## 🚀 Project Outcome

This project demonstrates an end-to-end data analytics workflow, covering data cleaning, relational database analysis, exploratory data analysis, statistical visualization, and interactive application development.

It provides an integrated approach to exploring movie industry trends and communicating analytical findings through an interactive dashboard.

---

**Project:** Reel Insights – TMDB Movie Analytics  
**Developed as part of:** GUVI Data Science / AI-ML Learning Program