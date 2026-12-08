from database import get_db_connection


def login(username, password):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT Account.a_id, Player.p_id, Player.username, Account.password
        FROM Account
        JOIN Player ON Player.a_id = Account.a_id
        WHERE Player.username = %s AND Account.password = %s
        """,
        (username, password),
    )
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row


def create_player(username, password):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT p_id FROM Player WHERE username = %s", (username,))
    if cursor.fetchone():
        cursor.close()
        connection.close()
        return False

    cursor.execute("SELECT COALESCE(MAX(a_id), 0) + 1 AS next_id FROM Account")
    account_id = cursor.fetchone()["next_id"]
    cursor.execute("SELECT COALESCE(MAX(p_id), 0) + 1 AS next_id FROM Player")
    player_id = cursor.fetchone()["next_id"]

    try:
        cursor.execute("START TRANSACTION")
        cursor.execute("INSERT INTO Account (a_id, password) VALUES (%s, %s)", (account_id, password))
        cursor.execute(
            "INSERT INTO Player (p_id, a_id, username) VALUES (%s, %s, %s)",
            (player_id, account_id, username),
        )
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def update_username(player_id, username):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("UPDATE Player SET username = %s WHERE p_id = %s", (username, player_id))
    connection.commit()
    updated = cursor.rowcount
    cursor.close()
    connection.close()
    return updated


def update_password(account_id, password):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("UPDATE Account SET password = %s WHERE a_id = %s", (password, account_id))
    connection.commit()
    updated = cursor.rowcount
    cursor.close()
    connection.close()
    return updated


def get_account(player_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT Account.a_id, Player.p_id, Player.username, Account.password
        FROM Account
        JOIN Player ON Player.a_id = Account.a_id
        WHERE Player.p_id = %s
        """,
        (player_id,),
    )
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row


def delete_account(player_id, account_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("START TRANSACTION")
        cursor.execute("SELECT b_id FROM Base WHERE p_id = %s FOR UPDATE", (player_id,))
        cursor.fetchall()
        cursor.execute("DELETE Inventory FROM Inventory JOIN Base ON Base.b_id = Inventory.b_id WHERE Base.p_id = %s", (player_id,))
        cursor.execute("DELETE FROM Base WHERE p_id = %s", (player_id,))
        cursor.execute("DELETE FROM Player WHERE p_id = %s AND a_id = %s", (player_id, account_id))
        cursor.execute("DELETE FROM Account WHERE a_id = %s", (account_id,))
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def list_races():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT race_id, name, description FROM Race ORDER BY name")
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def list_classes():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT c_id, name, description FROM Class ORDER BY name")
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def list_subclasses(class_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT sc_id, c_id, name, description FROM Subclass WHERE c_id = %s ORDER BY name",
        (class_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def list_skills(class_id, subclass_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT Skill.skill_id, Skill.name, Skill.description
        FROM Skill
        WHERE Skill.skill_id IN (
            SELECT skill_id FROM ClassSkill WHERE c_id = %s
        ) OR Skill.skill_id IN (
            SELECT SubclassSkill.skill_id
            FROM SubclassSkill
            JOIN Subclass ON Subclass.sc_id = SubclassSkill.sc_id
            WHERE Subclass.sc_id = %s AND Subclass.c_id = %s
        )
        ORDER BY Skill.name
        """,
        (class_id, subclass_id, class_id),
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def list_spells(race_id, class_id, subclass_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT DISTINCT Spell.name, Spell.description
        FROM Spell
        WHERE Spell.name IN (
            SELECT name FROM RaceSpell WHERE r_id = %s
        ) OR Spell.name IN (
            SELECT name FROM ClassSpell WHERE c_id = %s
        ) OR Spell.name IN (
            SELECT SubclassSpell.name
            FROM SubclassSpell
            JOIN Subclass ON Subclass.sc_id = SubclassSpell.sc_id
            WHERE Subclass.sc_id = %s AND Subclass.c_id = %s
        )
        ORDER BY Spell.name
        """,
        (race_id, class_id, subclass_id, class_id),
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def list_characters(player_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT b_id, name, race_id, class_id, subclass_id, money
        FROM Base
        WHERE p_id = %s
        ORDER BY name, b_id
        """,
        (player_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def get_character(character_id, player_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT b_id, p_id, name, race_id, class_id, subclass_id,
               strength, dexterity, constitution, intelligence, wisdom, charisma, money
        FROM Base
        WHERE b_id = %s AND p_id = %s
        """,
        (character_id, player_id),
    )
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row


def create_character(player_id, values):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT COALESCE(MAX(b_id), 0) + 1 AS next_id FROM Base")
    character_id = cursor.fetchone()["next_id"]

    cursor.execute(
        """
        INSERT INTO Base (
            b_id, p_id, name, race_id, class_id, subclass_id,
            strength, dexterity, constitution, intelligence, wisdom, charisma, money
        )
        SELECT %s, %s, %s, %s, %s, %s,
               %s, %s, %s, %s, %s, %s, %s
        FROM Subclass
        WHERE sc_id = %s AND c_id = %s
        """,
        (
            character_id,
            player_id,
            values["name"],
            values["race_id"],
            values["class_id"],
            values["subclass_id"],
            values["strength"],
            values["dexterity"],
            values["constitution"],
            values["intelligence"],
            values["wisdom"],
            values["charisma"],
            values["money"],
            values["subclass_id"],
            values["class_id"],
        ),
    )

    if cursor.rowcount != 1:
        connection.rollback()
        cursor.close()
        connection.close()
        return None

    connection.commit()
    cursor.close()
    connection.close()
    return character_id


def update_character(character_id, player_id, values):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        UPDATE Base
        SET name = %s, race_id = %s, class_id = %s, subclass_id = %s,
            strength = %s, dexterity = %s, constitution = %s,
            intelligence = %s, wisdom = %s, charisma = %s, money = %s
        WHERE b_id = %s AND p_id = %s
          AND EXISTS (
              SELECT 1 FROM Subclass
              WHERE sc_id = %s AND c_id = %s
          )
        """,
        (
            values["name"], values["race_id"], values["class_id"], values["subclass_id"],
            values["strength"], values["dexterity"], values["constitution"],
            values["intelligence"], values["wisdom"], values["charisma"], values["money"],
            character_id, player_id, values["subclass_id"], values["class_id"],
        ),
    )
    connection.commit()
    updated = cursor.rowcount
    cursor.close()
    connection.close()
    return updated


def delete_character(character_id, player_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("START TRANSACTION")
        cursor.execute("SELECT b_id FROM Base WHERE b_id = %s AND p_id = %s FOR UPDATE", (character_id, player_id))
        if not cursor.fetchone():
            connection.rollback()
            return False
        cursor.execute("DELETE FROM Inventory WHERE b_id = %s", (character_id,))
        cursor.execute("DELETE FROM Base WHERE b_id = %s AND p_id = %s", (character_id, player_id))
        connection.commit()
        return True
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def list_items():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT Item.i_id, Item.name, Item.price, Item.description,
               Equipment.type, Weapon.damage, Weapon.armor, Weapon.effect
        FROM Item
        LEFT JOIN Equipment ON Equipment.i_id = Item.i_id
        LEFT JOIN Weapon ON Weapon.i_id = Equipment.i_id
        ORDER BY Item.name, Item.i_id
        """
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def create_item(values):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT COALESCE(MAX(i_id), 0) + 1 AS next_id FROM Item")
    item_id = cursor.fetchone()["next_id"]
    cursor.execute(
        "INSERT INTO Item (i_id, name, price, description) VALUES (%s, %s, %s, %s)",
        (item_id, values["name"], values["price"], values["description"]),
    )
    connection.commit()
    cursor.close()
    connection.close()
    return item_id


def update_item(item_id, values):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        "UPDATE Item SET name = %s, price = %s, description = %s WHERE i_id = %s",
        (values["name"], values["price"], values["description"], item_id),
    )
    connection.commit()
    updated = cursor.rowcount
    cursor.close()
    connection.close()
    return updated


def get_item(item_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT Item.i_id, Item.name, Item.price, Item.description,
               Equipment.type, Weapon.damage, Weapon.armor, Weapon.effect
        FROM Item
        LEFT JOIN Equipment ON Equipment.i_id = Item.i_id
        LEFT JOIN Weapon ON Weapon.i_id = Equipment.i_id
        WHERE Item.i_id = %s
        """,
        (item_id,),
    )
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row


def list_inventory(character_id, player_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT Item.i_id, Item.name, Item.price, Item.description,
               Equipment.type, Weapon.damage, Weapon.armor, Weapon.effect
        FROM Inventory
        JOIN Base ON Base.b_id = Inventory.b_id
        JOIN Item ON Item.i_id = Inventory.i_id
        LEFT JOIN Equipment ON Equipment.i_id = Item.i_id
        LEFT JOIN Weapon ON Weapon.i_id = Equipment.i_id
        WHERE Inventory.b_id = %s AND Base.p_id = %s
        ORDER BY Item.name, Item.i_id
        """,
        (character_id, player_id),
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def remove_inventory_item(character_id, player_id, item_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        DELETE Inventory
        FROM Inventory
        JOIN Base ON Base.b_id = Inventory.b_id
        WHERE Inventory.b_id = %s AND Inventory.i_id = %s AND Base.p_id = %s
        """,
        (character_id, item_id, player_id),
    )
    connection.commit()
    removed = cursor.rowcount
    cursor.close()
    connection.close()
    return removed


def delete_item(item_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("START TRANSACTION")
        cursor.execute("SELECT i_id FROM Item WHERE i_id = %s FOR UPDATE", (item_id,))
        if not cursor.fetchone():
            connection.rollback()
            return False

        cursor.execute("DELETE FROM Weapon WHERE i_id = %s AND NOT EXISTS (SELECT 1 FROM Inventory WHERE i_id = %s)", (item_id, item_id))
        cursor.execute("DELETE FROM Equipment WHERE i_id = %s AND NOT EXISTS (SELECT 1 FROM Inventory WHERE i_id = %s)", (item_id, item_id))
        cursor.execute("DELETE FROM Item WHERE i_id = %s AND NOT EXISTS (SELECT 1 FROM Inventory WHERE i_id = %s)", (item_id, item_id))
        deleted = cursor.rowcount
        connection.commit()
        return deleted == 1
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def buy_item(character_id, player_id, item_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute("START TRANSACTION")
        cursor.execute("SELECT money FROM Base WHERE b_id = %s AND p_id = %s FOR UPDATE", (character_id, player_id))
        character = cursor.fetchone()
        cursor.execute("SELECT price FROM Item WHERE i_id = %s FOR UPDATE", (item_id,))
        item = cursor.fetchone()

        if not character or not item:
            connection.rollback()
            return "invalid"

        money = character[0]
        price = item[0]
        if price < 0 or money < price:
            connection.rollback()
            return "unavailable"

        cursor.execute(
            "SELECT 1 FROM Inventory WHERE b_id = %s AND i_id = %s",
            (character_id, item_id),
        )
        if cursor.fetchone():
            connection.rollback()
            return "owned"

        cursor.execute(
            "INSERT INTO Inventory (b_id, i_id) SELECT b_id, %s FROM Base WHERE b_id = %s AND p_id = %s",
            (item_id, character_id, player_id),
        )
        cursor.execute(
            "UPDATE Base SET money = money - %s WHERE b_id = %s AND p_id = %s",
            (price, character_id, player_id),
        )
        connection.commit()
        return "bought"
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def list_all_subclasses():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT sc.sc_id, sc.c_id, sc.name,
               c.name AS class_name
        FROM Subclass AS sc
        JOIN Class AS c ON c.c_id = sc.c_id
        ORDER BY c.name, sc.name
        """
    )
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def get_subclass(subclass_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT sc_id, c_id, name, description FROM Subclass WHERE sc_id = %s", (subclass_id,))
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row
