from flask import Flask, render_template#, requests
from database import get_db_connection

app = Flask(__name__)

@app.route("/")
def index():
  return render_template('index.html')

@app.route("/login")
def login():
  return render_template('login.html', registering=False, error=None, username="")

@app.route("/register")
def register():
  return render_template('login.html', registering=True, error=None, username="")

if __name__ == '__main__':  

  connection = get_db_connection()

  if connection.is_connected():
      print("Successfully connected to database!")

  app.run(debug=True)