-- Get the stored login value and player ID for an account
SELECT Account.a_id, Player.p_id, Player.username, Account.password
FROM Account
JOIN Player ON Player.a_id = Account.a_id
WHERE Account.a_id = 11

-- Change a player's username
UPDATE Player
SET username = 'Player1'
WHERE p_id = 1

-- Update the account's stored login value
UPDATE Account
SET password = 'GreatestPassword'
WHERE a_id = 11

-- List races for the character setup screen
SELECT race_id, name, description
FROM Race
ORDER BY name

-- List classes for the character setup screen
SELECT c_id, name, description
FROM Class
ORDER BY name

-- List subclasses for the selected class
SELECT sc_id, c_id, name, description
FROM Subclass
WHERE c_id = 1
ORDER BY name

-- List the skills available to the selected class and subclass
SELECT Skill.skill_id, Skill.name, Skill.description
FROM Skill
WHERE Skill.skill_id IN (
SELECT skill_id FROM ClassSkill WHERE c_id = 1) OR Skill.skill_id IN (
SELECT SubclassSkill.skill_id
FROM SubclassSkill
JOIN Subclass ON Subclass.sc_id = SubclassSkill.sc_id
WHERE Subclass.sc_id = 1 AND Subclass.c_id = 1)
ORDER BY Skill.name

-- List the spells available to the selected race, class, and subclass
SELECT Spell.name, Spell.description
FROM Spell
WHERE Spell.name IN (
SELECT name FROM RaceSpell WHERE r_id = 1) OR Spell.name IN (
SELECT name FROM ClassSpell WHERE c_id = 1) OR Spell.name IN (
SELECT SubclassSpell.name
FROM SubclassSpell
JOIN Subclass ON Subclass.sc_id = SubclassSpell.sc_id
WHERE Subclass.sc_id = 1 AND Subclass.c_id = 1)
ORDER BY Spell.name

-- Create a character with their chosen race, class, subclass, six stats, and starting gold
INSERT INTO Base (
b_id, p_id, name, race_id, class_id, subclass_id,
strength, dexterity, constitution, intelligence, wisdom, charisma, money)
SELECT
101, 1, 'Sheldon Cooper the Great', 1, 1, 1,
8, 14, 12, 16, 13,
10, 60
FROM Subclass
WHERE sc_id = 1 AND c_id = 1

-- List all characters belonging to one player
SELECT b_id, name, race_id, class_id, subclass_id, money
FROM Base
WHERE p_id = 1
ORDER BY name, b_id

-- Open one of the player's character sheets and show its stats and gold
SELECT b_id, p_id, name, race_id, class_id, subclass_id,
strength, dexterity, constitution, intelligence, wisdom, charisma, money
FROM Base
WHERE b_id = 101 AND p_id = 1

-- Edit the character's name, race, class, subclass, and six stats
UPDATE Base
SET name = 'Sheldon Cooper the Great', race_id = 1, class_id = 1,
subclass_id = 1, strength = 8, dexterity = 14,
constitution = 12, intelligence = 16,
wisdom = 13, charisma = 10
WHERE b_id = 101 AND p_id = 1
AND EXISTS (
SELECT 1 FROM Subclass
WHERE sc_id = 1 AND c_id = 1)

-- Add an item to the catalog
INSERT INTO Item (i_id, name, price, description)
VALUES (201, 'Spellbook', 25, 'A spellbook for a magical person probably')

-- List all catalog items and any equipment or weapon details
SELECT Item.i_id, Item.name, Item.price, Item.description,
Equipment.type, Weapon.damage, Weapon.armor, Weapon.effect
FROM Item
LEFT JOIN Equipment ON Equipment.i_id = Item.i_id
LEFT JOIN Weapon ON Weapon.i_id = Equipment.i_id
ORDER BY Item.name, Item.i_id

-- Change a catalog item's name, price, or description
UPDATE Item
SET name = 'Spellbook', price = 25, description = 'A spellbook for a magical person probably'
WHERE i_id = 201

-- List the items carried by one of the player's characters
SELECT Item.i_id, Item.name, Item.price, Item.description,
Equipment.type, Weapon.damage, Weapon.armor, Weapon.effect
FROM Inventory
JOIN Base ON Base.b_id = Inventory.b_id
JOIN Item ON Item.i_id = Inventory.i_id
LEFT JOIN Equipment ON Equipment.i_id = Item.i_id
LEFT JOIN Weapon ON Weapon.i_id = Equipment.i_id
WHERE Inventory.b_id = 101 AND Base.p_id = 1
ORDER BY Item.name, Item.i_id

-- Remove an item when the character uses or drops it
DELETE Inventory
FROM Inventory
JOIN Base ON Base.b_id = Inventory.b_id
WHERE Inventory.b_id = 101 AND Inventory.i_id = 201
AND Base.p_id = 1

-- Create an account and its player profile
START TRANSACTION

INSERT INTO Account (a_id, password)
VALUES (11, 'GreatestPassword')

INSERT INTO Player (p_id, a_id, username)
VALUES (1, 11, 'Player1')

COMMIT

-- Delete a player and account after their characters have been removed
START TRANSACTION

DELETE FROM Player WHERE p_id = 1 AND a_id = 11

DELETE FROM Account WHERE a_id = 11 AND ROW_COUNT() = 1

COMMIT

-- Delete a character and their inventory
START TRANSACTION

SELECT b_id
FROM Base
WHERE b_id = 101 AND p_id = 1
FOR UPDATE

DELETE Inventory
FROM Inventory
JOIN Base ON Base.b_id = Inventory.b_id
WHERE Base.b_id = 101 AND Base.p_id = 1

DELETE FROM Base WHERE b_id = 101 AND p_id = 1

COMMIT

-- Delete a catalog item that no character owns
START TRANSACTION

SELECT i_id FROM Item WHERE i_id = 201 FOR UPDATE

DELETE FROM Weapon
WHERE i_id = 201 AND NOT EXISTS (
SELECT 1 FROM Inventory WHERE i_id = 201)

DELETE FROM Equipment
WHERE i_id = 201 AND NOT EXISTS (
SELECT 1 FROM Inventory WHERE i_id = 201)

DELETE FROM Item
WHERE i_id = 201 AND NOT EXISTS (
SELECT 1 FROM Inventory WHERE i_id = 201)

COMMIT

-- Buy an item if the character can afford it and does not already own it
START TRANSACTION

SELECT money FROM Base WHERE b_id = 101 AND p_id = 1 FOR UPDATE

SELECT price FROM Item WHERE i_id = 201 FOR UPDATE

INSERT INTO Inventory (b_id, i_id)
SELECT Base.b_id, Item.i_id
FROM Base
JOIN Item ON Item.i_id = 201
WHERE Base.b_id = 101 AND Base.p_id = 1
AND Item.price >= 0 AND Base.money >= Item.price
AND NOT EXISTS (
SELECT 1 FROM Inventory WHERE b_id = 101 AND i_id = 201)

UPDATE Base
JOIN Item ON Item.i_id = 201
SET Base.money = Base.money - Item.price
WHERE Base.b_id = 101 AND Base.p_id = 1 AND ROW_COUNT() = 1

COMMIT
