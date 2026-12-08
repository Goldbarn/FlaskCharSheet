from flask import Flask, redirect, render_template, request, session, url_for
from database import get_db_connection

app = Flask(__name__)
app.secret_key = "my_secret_key"

@app.route("/")
def index():
  return render_template('index.html')

@app.route("/login", methods=["GET", "POST"])
def login():
  if request.method == "POST":
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
      """
      SELECT p.p_id, p.username
      FROM player AS p
      JOIN account AS a ON a.a_id = p.a_id
      WHERE p.username = %s AND a.password = %s
      """,
      (username, password),
    )
    player = cursor.fetchone()
    cursor.close()
    connection.close()
    if player:
      session.clear()
      session["player_id"] = player["p_id"]
      session["username"] = player["username"]
      return redirect(url_for("main"))

    return render_template("login.html", registering=False, error="Invalid username or password.", username=username)
  return render_template('login.html', registering=False, error=None, username="")

@app.route("/register", methods=["GET", "POST"])
def register():
  if request.method == "POST":
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT p_id FROM player WHERE username = %s", (username,))
    if cursor.fetchone():
      cursor.close()
      connection.close()
      return render_template('login.html', registering=True, error="Username already taken.", username=username)
    cursor.execute("SELECT COALESCE(MAX(a_id), 0) + 1 AS next_id FROM Account")
    a_id = cursor.fetchone()["next_id"]

    cursor.execute("SELECT COALESCE(MAX(p_id), 0) + 1 AS next_id FROM Player")
    p_id = cursor.fetchone()["next_id"]
    cursor.execute("START TRANSACTION")
    cursor.execute(
      """
      INSERT INTO Account (a_id, password)
      VALUES (%s, %s)
      """,
      (a_id, password)
    )
    cursor.execute(
      """
      INSERT INTO Player (p_id, a_id, username)
      VALUES (%s, %s, %s)
      """,
      (p_id, a_id, username)
    )
    connection.commit()
    cursor.close()
    connection.close()
    return redirect(url_for("login"))
    
  return render_template('login.html', registering=True, error=None, username="")

@app.route("/main")
def main():
  if "player_id" not in session:
    return redirect(url_for("login"))

  return render_template(
    "base.html",
    username=session["username"]
  )

@app.route("/character_sheet")
def character_sheet():
  if "player_id" not in session:
    return redirect(url_for("login"))

  return render_template("charSheet.html")

@app.route("/logout", methods=["POST"])
def logout():
  session.clear()
  return redirect(url_for("login"))

if __name__ == '__main__':  

  connection = get_db_connection()

  if connection.is_connected():
      print("Successfully connected to database!")

  app.run(debug=True)