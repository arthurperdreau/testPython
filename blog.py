from flask import Flask, render_template, request, redirect, url_for
import psycopg2
import psycopg2.extras

app = Flask(__name__)

def db_connect():
    conn = psycopg2.connect(
        dbname="app",
        user="app",
        password="!ChangeMe!",
        host="localhost",
        port="5439"
    )
    return conn

@app.route('/')
def index():
    conn = db_connect()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute("""
        SELECT a.id, a.title, a.content, c.name AS category_name
        FROM article a
        LEFT JOIN category c ON a.category_id = c.id
        ORDER BY a.id DESC
    """)
    posts = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('index.html', posts=posts)

@app.route('/add', methods=['GET', 'POST'])
def add():
    conn = db_connect()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
    cur.execute("SELECT * FROM category ORDER BY name")
    categories = cur.fetchall()

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        category_id = int(request.form['category_id']) if request.form.get('category_id') else None

        cur.execute("SELECT id FROM category WHERE id = %s", (category_id,))
        if not cur.fetchone():
            cur.close()
            conn.close()
            return "catégorie invalide", 400

        cur.execute(
            "INSERT INTO article (title, content, category_id) VALUES (%s, %s, %s)",
            (title, content, category_id)
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('index'))

    cur.close()
    conn.close()
    return render_template('add.html', categories=categories)

if __name__ == '__main__':
    app.run(debug=True)
