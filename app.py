import secrets

from flask import Flask, abort, redirect, render_template, request, session, url_for
import repository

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

        player = repository.login(username, password)

        if player:
            session.clear()
            session["player_id"] = player["p_id"]
            session["account_id"] = player["a_id"]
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

        if not repository.create_player(username, password):
            return render_template("login.html", registering=True, error="Username already taken.", username=username)

        return redirect(url_for("login"))

    return render_template("login.html", registering=True, error=None, username="")


@app.route("/main")
def main():
    if "player_id" not in session:
        return redirect(url_for("login"))

    ensure_form_token()
    characters = repository.list_characters(session["player_id"])

    return render_template("index.html", username=session["username"], characters=characters)


def load_sheet_choices():
    races = repository.list_races()
    subclasses = repository.list_all_subclasses()
    classes = repository.list_classes()
    return races, subclasses, classes


def load_sheet_data(character_id=None):
    races, subclasses, classes = load_sheet_choices()

    if character_id:
        character = repository.get_character(character_id, session["player_id"])
        if not character:
            abort(404)
    else:
        character = {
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

    class_id = character.get("class_id")
    subclass_id = character.get("subclass_id")

    if subclass_id:
        subclass = repository.get_subclass(subclass_id)
        if subclass:
            class_id = subclass["c_id"]

    skills = repository.list_skills(class_id, subclass_id) if class_id and subclass_id else []
    granted_skill_ids = {skill["skill_id"] for skill in skills}
    spells = repository.list_spells(character.get("race_id"), class_id, subclass_id) if character.get("race_id") and class_id and subclass_id else []
    inventory = repository.list_inventory(character_id, session["player_id"]) if character_id else []
    catalog_items = repository.list_items()

    proficiency_bonus = 2
    modifiers = {ability: (character[ability] - 10) // 2 for ability in ABILITIES}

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
        "catalog_items": catalog_items,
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

        races = repository.list_races()
        subclasses = repository.list_all_subclasses()

        if not any(race["race_id"] == race_id for race in races):
            error = "Please choose a valid race."

        subclass = next((row for row in subclasses if row["sc_id"] == subclass_id), None)
        if not subclass:
            error = "Please choose a valid subclass."

        if error:
            data = load_sheet_data(character_id)
            data.update(error=error, saved=False, character_id=character_id)
            return render_template("charSheet.html", **data)

        class_id = subclass["c_id"]
        values.update({
            "name": name,
            "race_id": race_id,
            "class_id": class_id,
            "subclass_id": subclass_id,
            "money": money,
        })

        if character_id:
            updated = repository.update_character(character_id, session["player_id"], values)
            if not updated:
                abort(404)
            new_character_id = character_id
        else:
            new_character_id = repository.create_character(session["player_id"], values)
            if not new_character_id:
                abort(400)

        return redirect(url_for("character_sheet", character_id=new_character_id) + "?saved=1")

    data = load_sheet_data(character_id)
    data.update(saved=request.args.get("saved") == "1", error=None, character_id=character_id)
    return render_template("charSheet.html", **data)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/account", methods=["GET", "POST"])
def account():
    if "player_id" not in session:
        return redirect(url_for("login"))

    ensure_form_token()
    error = None

    if request.method == "POST":
        if not valid_form_token():
            abort(403)

        action = request.form.get("action")
        if action == "update_profile":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            if not username:
                error = "Username is required."
            elif username != session["username"] and repository.update_username(session["player_id"], username) != 1:
                error = "Could not update the username."
            elif password:
                repository.update_password(session["account_id"], password)
            if not error:
                session["username"] = username
                return redirect(url_for("account") + "?saved=1")

        elif action == "delete_account":
            repository.delete_account(session["player_id"], session["account_id"])
            session.clear()
            return redirect(url_for("login"))

    profile = repository.get_account(session["player_id"])
    return render_template(
        "account.html",
        profile=profile,
        error=error,
        saved=request.args.get("saved") == "1",
    )


@app.route("/catalog", methods=["GET", "POST"])
def catalog():
    if "player_id" not in session:
        return redirect(url_for("login"))

    ensure_form_token()
    error = None

    if request.method == "POST":
        if not valid_form_token():
            abort(403)

        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        try:
            price = int(request.form.get("price", ""))
        except (TypeError, ValueError):
            price = -1

        if not name or len(name) > 30:
            error = "Item name is required and must be 30 characters or fewer."
        elif price < 0:
            error = "Price must be zero or greater."
        else:
            repository.create_item({"name": name, "price": price, "description": description})
            return redirect(url_for("catalog") + "?saved=1")

    return render_template("catalog.html", items=repository.list_items(), error=error,
                           saved=request.args.get("saved") == "1")


@app.route("/catalog/<int:item_id>/update", methods=["POST"])
def update_catalog_item(item_id):
    if "player_id" not in session:
        return redirect(url_for("login"))
    if not valid_form_token():
        abort(403)

    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    try:
        price = int(request.form.get("price", ""))
    except (TypeError, ValueError):
        abort(400)

    if not name or len(name) > 30 or price < 0:
        abort(400)

    repository.update_item(item_id, {"name": name, "price": price, "description": description})
    return redirect(url_for("catalog") + "?saved=1")


@app.route("/catalog/<int:item_id>/delete", methods=["POST"])
def delete_catalog_item(item_id):
    if "player_id" not in session:
        return redirect(url_for("login"))
    if not valid_form_token():
        abort(403)

    repository.delete_item(item_id)
    return redirect(url_for("catalog") + "?saved=1")


@app.route("/character_sheet/<int:character_id>/delete", methods=["POST"])
def delete_character(character_id):
    if "player_id" not in session:
        return redirect(url_for("login"))
    if not valid_form_token():
        abort(403)

    repository.delete_character(character_id, session["player_id"])
    return redirect(url_for("main"))


@app.route("/character_sheet/<int:character_id>/inventory", methods=["POST"])
def inventory_action(character_id):
    if "player_id" not in session:
        return redirect(url_for("login"))
    if not valid_form_token():
        abort(403)

    item_id = int(request.form["item_id"])
    action = request.form.get("action")

    if action == "buy":
        result = repository.buy_item(character_id, session["player_id"], item_id)
        if result == "bought":
            return redirect(url_for("character_sheet", character_id=character_id) + "?saved=1")
        if result == "owned":
            message = "owned=1"
        elif result == "unavailable":
            message = "unavailable=1"
        else:
            message = "invalid=1"
        return redirect(url_for("character_sheet", character_id=character_id) + "?" + message)

    if action == "remove":
        repository.remove_inventory_item(character_id, session["player_id"], item_id)

    return redirect(url_for("character_sheet", character_id=character_id) + "?saved=1")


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


def ability_modifier(score):
    return (score - 10) // 2


if __name__ == '__main__':
    app.run(debug=True)