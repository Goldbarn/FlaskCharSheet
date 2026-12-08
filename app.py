import secrets

from flask import Flask, abort, redirect, render_template, request, session, url_for
from database import get_db_connection

app = Flask(__name__)
app.secret_key = "my_secret_key"

SKILL_ABILITIES = {
    "Acrobatics": "dexterity",
    "Animal Handling": "wisdom",
    "Arcana": "intelligence",
    "Athletics": "strength",
    "Deception": "charisma",
    "History": "intelligence",
    "Insight": "wisdom",
    "Intimidation": "charisma",
    "Investigation": "intelligence",
    "Medicine": "wisdom",
    "Nature": "intelligence",
    "Perception": "wisdom",
    "Performance": "charisma",
    "Persuasion": "charisma",
    "Religion": "intelligence",
    "Sleight of Hand": "dexterity",
    "Stealth": "dexterity",
    "Survival": "wisdom",
}

ABILITIES = (
    "strength",
    "dexterity",
    "constitution",
    "intelligence",
    "wisdom",
    "charisma",
)


def ensure_form_token():
    if not session.get("form_token"):
        session["form_token"] = secrets.token_hex(16)


def valid_form_token():
    return request.form.get("form_token") == session.get("form_token")


def ability_modifier(score):
    return (score - 10) // 2


def signed(value):
    return f"+{value}" if value >= 0 else str(value)


def empty_character():
    return {
        "name": "",
        "race_id": None,
        "class_id": None,
        "subclass_id": None,
        "money": 0,
        "strength": 10,
        "dexterity": 10,
        "constitution": 10,
        "intelligence": 10,
        "wisdom": 10,
        "charisma": 10,
    }


def close(cursor=None, connection=None):
    if cursor:
        cursor.close()
    if connection:
        connection.close()


@app.route("/")
def index():
    if "player_id" not in session:
        return redirect(url_for("login"))
    return redirect(url_for("main"))


@app.route("/login", methods=["GET", "POST"])
def login():
    ensure_form_token()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT p.p_id, p.username
            FROM Player AS p
            JOIN Account AS a ON a.a_id = p.a_id
            WHERE p.username = %s AND a.password = %s
            """,
            (username, password),
        )
        player = cursor.fetchone()
        close(cursor, connection)

        if player:
            session.clear()
            session["player_id"] = player["p_id"]
            session["username"] = player["username"]
            ensure_form_token()
            return redirect(url_for("main"))

        return render_template("login.html", registering=False, error="Invalid username or password.", username=username)
    return render_template("login.html", registering=False, error=None, username="")


@app.route("/register", methods=["GET", "POST"])
def register():
    ensure_form_token()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT p_id FROM Player WHERE username = %s", (username,))
        if cursor.fetchone():
            close(cursor, connection)
            return render_template("login.html", registering=True, error="Username already taken.", username=username)

        cursor.execute("SELECT COALESCE(MAX(a_id), 0) + 1 AS next_id FROM Account")
        account_id = cursor.fetchone()["next_id"]
        cursor.execute("SELECT COALESCE(MAX(p_id), 0) + 1 AS next_id FROM Player")
        player_id = cursor.fetchone()["next_id"]

        try:
            cursor.execute("START TRANSACTION")
            cursor.execute("INSERT INTO Account (a_id, password) VALUES (%s, %s)", (account_id, password))
            cursor.execute("INSERT INTO Player (p_id, a_id, username) VALUES (%s, %s, %s)", (player_id, account_id, username))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            close(cursor, connection)

        return redirect(url_for("login"))

    return render_template("login.html", registering=True, error=None, username="")


@app.route("/main")
def main():
    if "player_id" not in session:
        return redirect(url_for("login"))

    ensure_form_token()
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT b_id, name FROM Base WHERE p_id = %s ORDER BY name",
        (session["player_id"],),
    )
    characters = cursor.fetchall()
    close(cursor, connection)

    return render_template("index.html", username=session["username"], characters=characters)


def load_sheet_choices(cursor):
    cursor.execute("SELECT race_id, name FROM Race ORDER BY name")
    races = cursor.fetchall()

    cursor.execute(
        """
        SELECT sc.sc_id, sc.c_id, sc.name,
               c.name AS class_name
        FROM Subclass AS sc
        JOIN Class AS c ON c.c_id = sc.c_id
        ORDER BY c.name, sc.name
        """
    )
    subclasses = cursor.fetchall()

    cursor.execute("SELECT skill_id, name FROM Skill ORDER BY name")
    skills = cursor.fetchall()
    return races, subclasses, skills


def load_sheet_data(character_id=None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    races, subclasses, skills = load_sheet_choices(cursor)

    if character_id:
        cursor.execute(
            "SELECT * FROM Base WHERE b_id = %s AND p_id = %s",
            (character_id, session["player_id"]),
        )
        character = cursor.fetchone()
        if not character:
            close(cursor, connection)
            abort(404)
    else:
        character = empty_character()

    class_id = character.get("class_id")
    subclass_id = character.get("subclass_id")

    if subclass_id:
        cursor.execute("SELECT c_id FROM Subclass WHERE sc_id = %s", (subclass_id,))
        subclass = cursor.fetchone()
        if subclass:
            class_id = subclass["c_id"]

    granted_skill_ids = set()
    if class_id:
        cursor.execute("SELECT skill_id FROM ClassSkill WHERE c_id = %s", (class_id,))
        granted_skill_ids.update(row["skill_id"] for row in cursor.fetchall())
    if subclass_id:
        cursor.execute("SELECT skill_id FROM SubclassSkill WHERE sc_id = %s", (subclass_id,))
        granted_skill_ids.update(row["skill_id"] for row in cursor.fetchall())

    spell_names = set()
    if character.get("race_id"):
        cursor.execute("SELECT name FROM RaceSpell WHERE r_id = %s", (character["race_id"],))
        spell_names.update(row["name"] for row in cursor.fetchall())
    if class_id:
        cursor.execute("SELECT name FROM ClassSpell WHERE c_id = %s", (class_id,))
        spell_names.update(row["name"] for row in cursor.fetchall())
    if subclass_id:
        cursor.execute("SELECT name FROM SubclassSpell WHERE sc_id = %s", (subclass_id,))
        spell_names.update(row["name"] for row in cursor.fetchall())
    spells = sorted(spell_names)

    inventory = []
    if character_id:
        cursor.execute(
            """
            SELECT i.i_id, i.name, i.price,
                   e.type AS equipment_type,
                   w.damage AS weapon_damage,
                   w.armor AS weapon_armor,
                   w.effect AS weapon_effect
            FROM Inventory AS inv
            JOIN Item AS i ON i.i_id = inv.i_id
            LEFT JOIN Equipment AS e ON e.i_id = i.i_id
            LEFT JOIN Weapon AS w ON w.i_id = i.i_id
            WHERE inv.b_id = %s
            ORDER BY i.name
            """,
            (character_id,),
        )
        inventory = cursor.fetchall()

    close(cursor, connection)

    proficiency_bonus = 2
    modifiers = {ability: ability_modifier(character[ability]) for ability in ABILITIES}

    skill_modifiers = {}
    for skill in skills:
        ability = SKILL_ABILITIES.get(skill["name"])
        skill["ability"] = ability
        modifier = modifiers.get(ability, 0)
        if skill["skill_id"] in granted_skill_ids:
            modifier += proficiency_bonus
        skill_modifiers[skill["skill_id"]] = modifier

    character["class_id"] = class_id

    return {
        "character": character,
        "races": races,
        "subclasses": subclasses,
        "skills": skills,
        "granted_skill_ids": granted_skill_ids,
        "skill_modifiers": skill_modifiers,
        "modifiers": modifiers,
        "proficiency_bonus": proficiency_bonus,
        "spells": spells,
        "inventory": inventory,
    }


@app.route("/character_sheet", methods=["GET", "POST"])
@app.route("/character_sheet/<int:character_id>", methods=["GET", "POST"])
def character_sheet(character_id=None):
    if "player_id" not in session:
        return redirect(url_for("login"))

    ensure_form_token()

    if request.method == "POST":
        if not valid_form_token():
            abort(403)

        name = request.form.get("name", "").strip()
        race_id = request.form.get("race_id", "")
        subclass_id = request.form.get("subclass_id", "")

        try:
            race_id = int(race_id)
            subclass_id = int(subclass_id)
            money = int(request.form["money"])
            values = {ability: int(request.form[ability]) for ability in ABILITIES}
        except (KeyError, TypeError, ValueError):
            error = "Please enter valid character values."
            data = load_sheet_data(character_id)
            data.update(error=error, saved=False, character_id=character_id)
            return render_template("charSheet.html", **data)

        if not name or len(name) > 30:
            error = "Character name is required and must be 30 characters or fewer."
        elif not 0 <= money <= 2147483647:
            error = "Gold must be between 0 and 2147483647."
        elif any(score < 1 or score > 30 for score in values.values()):
            error = "Ability scores must be between 1 and 30."
        else:
            error = None

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT race_id FROM Race WHERE race_id = %s", (race_id,))
        race = cursor.fetchone()
        cursor.execute("SELECT sc_id, c_id FROM Subclass WHERE sc_id = %s", (subclass_id,))
        subclass = cursor.fetchone()

        if not race:
            error = "Please choose a valid race."
        if not subclass:
            error = "Please choose a valid subclass."

        if error:
            close(cursor, connection)
            data = load_sheet_data(character_id)
            data.update(error=error, saved=False, character_id=character_id)
            return render_template("charSheet.html", **data)

        class_id = subclass["c_id"]
        parameters = (
            race_id,
            class_id,
            subclass_id,
            name,
            values["strength"],
            values["dexterity"],
            values["constitution"],
            values["intelligence"],
            values["wisdom"],
            values["charisma"],
            money,
        )

        try:
            if character_id:
                cursor.execute(
                    "SELECT b_id FROM Base WHERE b_id=%s AND p_id=%s",
                    (character_id, session["player_id"]),
                )
                if not cursor.fetchone():
                    close(cursor, connection)
                    abort(404)

                cursor.execute(
                    """
                    UPDATE Base
                    SET race_id=%s, class_id=%s, subclass_id=%s, name=%s,
                        strength=%s, dexterity=%s, constitution=%s,
                        intelligence=%s, wisdom=%s, charisma=%s, money=%s
                    WHERE b_id=%s AND p_id=%s
                    """,
                    parameters + (character_id, session["player_id"]),
                )
                connection.commit()
                new_character_id = character_id
            else:
                cursor.execute("SELECT COALESCE(MAX(b_id), 0) + 1 AS next_id FROM Base")
                new_character_id = cursor.fetchone()["next_id"]
                cursor.execute(
                    """
                    INSERT INTO Base
                    (b_id, p_id, race_id, class_id, subclass_id, name,
                     strength, dexterity, constitution, intelligence,
                     wisdom, charisma, money)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (new_character_id, session["player_id"] ) + parameters,
                )
                connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            close(cursor, connection)

        return redirect(url_for("character_sheet", character_id=new_character_id) + "?saved=1")

    data = load_sheet_data(character_id)
    data.update(saved=request.args.get("saved") == "1", error=None, character_id=character_id)
    return render_template("charSheet.html", **data)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == '__main__':
    connection = get_db_connection()
    if connection.is_connected():
        print("Successfully connected to database!")
    connection.close()
    app.run(debug=True)