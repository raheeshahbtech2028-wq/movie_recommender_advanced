from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Needed for sessions

# Load datasets
movies = pd.read_csv("tmdb_5000_movies.csv")
credits = pd.read_csv("tmdb_5000_credits.csv")

# Merge datasets on title
movies = movies.merge(credits, on='title')

# Keep relevant columns
movies = movies[['movie_id', 'title', 'overview', 'genres', 'cast', 'vote_average']]

# Drop rows with missing data
movies.dropna(inplace=True)

# Convert genres and cast from string to lists
import ast

def convert(text):
    L = []
    try:
        for i in ast.literal_eval(text):
            L.append(i['name'])
    except:
        pass
    return L

movies['genres'] = movies['genres'].apply(convert)
movies['cast'] = movies['cast'].apply(convert)

# Recommendation function
def recommend(movie_name):
    movie = movies[movies['title'].str.lower() == movie_name.lower()]

    if movie.empty:
        return []

    recommended = movies.sample(10)  # Random 10 for demo

    result = []
    for _, row in recommended.iterrows():
        poster_url = f"https://image.tmdb.org/t/p/w500/{row['movie_id']}.jpg"
        result.append({
            "movie_id": row['movie_id'],
            "title": row['title'],
            "poster": poster_url,
            "cast": ", ".join(row['cast'])[:150] + '...',
            "overview": row['overview'],
            "genres": ", ".join(row['genres']),
            "rating": row['vote_average']
        })
    return result

@app.route("/", methods=["GET", "POST"])
def home():
    recommendations = []
    query = None

    if request.method == "POST":
        query = request.form["movie_name"]
        recommendations = recommend(query)

    return render_template("index.html", recommendations=recommendations, query=query)

@app.route("/movie/<int:movie_id>")
def movie_detail(movie_id):
    movie = movies[movies['movie_id'] == movie_id].iloc[0]
    poster_url = f"https://image.tmdb.org/t/p/w500/{movie_id}.jpg"
    return render_template("movie_detail.html", movie=movie, poster=poster_url)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form['username']
        password = request.form['password']
        # Dummy authentication logic (you can add real logic later)
        if username == "user" and password == "pass":
            session['user'] = username
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error="Invalid credentials")
    return render_template('login.html')

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # Here, you would handle registration logic (e.g., save to a database)
        return redirect(url_for('login'))
    return render_template('register.html')

if __name__ == "__main__":
    app.run(debug=True)