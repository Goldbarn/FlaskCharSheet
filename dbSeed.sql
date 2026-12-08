-- Simple SRD-inspired D&D 5e seed data.
-- Descriptions are original short summaries, not copied spell or rule text.
-- Run after dbSchema.sql in the selected database.

START TRANSACTION;

-- Races
INSERT IGNORE INTO Race (race_id, name, description) VALUES
  (1, 'Human', 'Adaptable people known for broad talents and ambition.'),
  (2, 'Dwarf', 'Hardy folk with a strong tradition of craft and endurance.'),
  (3, 'Elf', 'Graceful, perceptive people with a long-standing magical heritage.'),
  (4, 'Halfling', 'Small, cheerful folk noted for luck and courage.'),
  (5, 'Dragonborn', 'Draconic humanoids who carry elemental breath and pride.'),
  (6, 'Gnome', 'Curious small folk with a strong gift for intellect and magic.'),
  (7, 'Half-Elf', 'Versatile people blending human flexibility and elven grace.'),
  (8, 'Half-Orc', 'Strong, determined people shaped by enduring adversity.'),
  (9, 'Tiefling', 'People descended from a fiendish lineage, often strongly individualistic.');

-- Classes
INSERT IGNORE INTO Class (c_id, name, description) VALUES
  (1, 'Barbarian', 'A fierce warrior who draws strength from primal fury.'),
  (2, 'Bard', 'An inspiring performer who uses lore and magic.'),
  (3, 'Cleric', 'A devoted champion who uses divine magic.'),
  (4, 'Druid', 'A nature-attuned caster who channels the wild.'),
  (5, 'Fighter', 'A trained combatant skilled with weapons and tactics.'),
  (6, 'Monk', 'A disciplined martial artist who uses inner power.'),
  (7, 'Paladin', 'A sworn defender empowered by sacred purpose.'),
  (8, 'Ranger', 'A capable wilderness warrior and hunter.'),
  (9, 'Rogue', 'A stealthy expert in skill, precision, and opportunity.'),
  (10, 'Sorcerer', 'A natural-born spellcaster shaped by an inner source.'),
  (11, 'Warlock', 'A magic wielder empowered by a pact.'),
  (12, 'Wizard', 'A scholarly caster who studies and prepares spells.');

-- Subclasses
INSERT IGNORE INTO Subclass (sc_id, c_id, name, description) VALUES
  (101, 1, 'Berserker', 'Relentless combat style fueled by fierce rage.'),
  (201, 2, 'College of Lore', 'Broad knowledge and persuasive magical support.'),
  (301, 3, 'Life Domain', 'Divine practice devoted to healing and preservation.'),
  (401, 4, 'Circle of the Land', 'Druidic practice strengthened by a chosen terrain.'),
  (501, 5, 'Champion', 'Direct combat mastery through athletic skill.'),
  (601, 6, 'Way of the Open Hand', 'Martial discipline focused on precise unarmed techniques.'),
  (701, 7, 'Oath of Devotion', 'Sacred oath centered on courage and honesty.'),
  (801, 8, 'Hunter', 'Woodcraft and tactics adapted to dangerous prey.'),
  (901, 9, 'Thief', 'Stealth, dexterity, and quick improvisation.'),
  (1001, 10, 'Draconic Bloodline', 'Magic inherited from draconic ancestry.'),
  (1101, 11, 'Fiend Patron', 'Pact magic granted by a fiendish patron.'),
  (1201, 12, 'School of Evocation', 'Focused study of damaging and protective magic.');

-- Skills
INSERT IGNORE INTO Skill (skill_id, name, description) VALUES
  (1, 'Acrobatics', 'Agility, balance, tumbling, and aerial movement.'),
  (2, 'Animal Handling', 'Calm, train, guide, or understand animals.'),
  (3, 'Arcana', 'Knowledge of spells, magic, and magical places.'),
  (4, 'Athletics', 'Physical exertion such as climbing, jumping, and swimming.'),
  (5, 'Deception', 'Concealing the truth or misleading others.'),
  (6, 'History', 'Knowledge of past events, people, and civilizations.'),
  (7, 'Insight', 'Reading motives and noticing whether others are sincere.'),
  (8, 'Intimidation', 'Influencing others through threats or force of presence.'),
  (9, 'Investigation', 'Searching for clues and reasoning about evidence.'),
  (10, 'Medicine', 'Diagnosing injury and providing physical care.'),
  (11, 'Nature', 'Knowledge of plants, animals, weather, and terrain.'),
  (12, 'Perception', 'Noticing details and detecting hazards or hidden things.'),
  (13, 'Performance', 'Entertaining an audience through an artistic skill.'),
  (14, 'Persuasion', 'Influencing people through tact and confidence.'),
  (15, 'Religion', 'Knowledge of deities, rites, and religious traditions.'),
  (16, 'Sleight of Hand', 'Manual tricks, careful manipulation, and picking pockets.'),
  (17, 'Stealth', 'Moving quietly and avoiding notice.'),
  (18, 'Survival', 'Tracking, foraging, and navigating the wilderness.');

-- General class skill examples. Each class receives broad representative choices.
INSERT IGNORE INTO ClassSkill (c_id, skill_id) VALUES
  (1, 4), (1, 11), (1, 18),
  (2, 1), (2, 13), (2, 14),
  (3, 7), (3, 10), (3, 15),
  (4, 2), (4, 11), (4, 18),
  (5, 4), (5, 7), (5, 12),
  (6, 1), (6, 7), (6, 12),
  (7, 7), (7, 8), (7, 14),
  (8, 2), (8, 12), (8, 18),
  (9, 1), (9, 9), (9, 16), (9, 17),
  (10, 3), (10, 8), (10, 14),
  (11, 3), (11, 5), (11, 8),
  (12, 3), (12, 6), (12, 9), (12, 15);

-- Subclass examples
INSERT IGNORE INTO SubclassSkill (sc_id, skill_id) VALUES
  (201, 6), (201, 9),
  (401, 11), (401, 18),
  (501, 4),
  (801, 12), (801, 18),
  (901, 16), (901, 17),
  (1201, 3);

-- A small, general spell list suitable for lookup and linking
INSERT IGNORE INTO Spell (name, description) VALUES
  ('Acid Splash', 'A small amount of acid damages one or more nearby targets.'),
  ('Bane', 'A curse makes several affected creatures less effective.'),
  ('Bless', 'A blessing improves the rolls of several willing creatures.'),
  ('Burning Hands', 'A cone of flame erupts from the caster.'),
  ('Charm Person', 'A creature becomes friendly toward the caster under the spell.'),
  ('Cure Wounds', 'A touch restores vitality to a wounded creature.'),
  ('Dancing Lights', 'Several small floating lights illuminate an area.'),
  ('Detect Magic', 'The caster senses nearby magical effects.'),
  ('Druidcraft', 'Minor natural effects communicate or demonstrate druidic magic.'),
  ('Eldritch Blast', 'A focused burst of force strikes a target.'),
  ('Fire Bolt', 'A mote of fire strikes a creature or object.'),
  ('Guidance', 'A willing creature receives help with a single effort.'),
  ('Guiding Bolt', 'A flash of energy damages a foe and reveals it.'),
  ('Healing Word', 'A brief prayer restores vitality at a distance.'),
  ('Mage Armor', 'Protective magical force improves a target’s defense.'),
  ('Mage Hand', 'A spectral hand performs simple tasks at range.'),
  ('Magic Missile', 'Several magical darts strike selected targets.'),
  ('Prestidigitation', 'Small, harmless magical effects create minor changes.'),
  ('Ray of Frost', 'Cold energy harms a target and slows its movement.'),
  ('Sacred Flame', 'Divine fire appears around a creature.'),
  ('Shield', 'An instant barrier protects the caster.'),
  ('Shillelagh', 'A natural weapon becomes magically potent.'),
  ('Thorn Whip', 'A thorned vine lashes toward a distant target.'),
  ('Thunderwave', 'Forceful sound erupts outward from the caster.'),
  ('Thaumaturgy', 'Minor supernatural effects alter light, sound, or appearance.'),
  ('Hellish Rebuke', 'A harmful retort punishes a creature that wounds the caster.');

-- Race spell examples
INSERT IGNORE INTO RaceSpell (r_id, name) VALUES
  (3, 'Dancing Lights'),
  (6, 'Prestidigitation'),
  (9, 'Thaumaturgy'),
  (9, 'Hellish Rebuke');

-- Class spell examples
INSERT IGNORE INTO ClassSpell (c_id, name) VALUES
  (2, 'Bane'), (2, 'Charm Person'), (2, 'Healing Word'),
  (3, 'Bless'), (3, 'Cure Wounds'), (3, 'Guiding Bolt'), (3, 'Healing Word'),
  (4, 'Druidcraft'), (4, 'Guidance'), (4, 'Shillelagh'), (4, 'Thorn Whip'),
  (7, 'Bless'), (7, 'Cure Wounds'),
  (10, 'Burning Hands'), (10, 'Mage Armor'), (10, 'Magic Missile'),
  (11, 'Eldritch Blast'), (11, 'Charm Person'),
  (12, 'Mage Armor'), (12, 'Magic Missile'), (12, 'Shield'),
  (12, 'Burning Hands'), (12, 'Detect Magic'), (12, 'Fire Bolt'),
  (12, 'Mage Hand'), (12, 'Prestidigitation'), (12, 'Ray of Frost');

-- Subclass spell examples
INSERT IGNORE INTO SubclassSpell (sc_id, name) VALUES
  (301, 'Cure Wounds'),
  (301, 'Guiding Bolt'),
  (1101, 'Burning Hands'),
  (1201, 'Burning Hands'),
  (1201, 'Shield');

-- General SRD equipment and weapons
INSERT IGNORE INTO Item (i_id, name, price, description) VALUES
  (1, 'Backpack', 200, 'A sturdy container for carrying equipment.'),
  (2, 'Bedroll', 100, 'Simple bedding for travel and camping.'),
  (3, 'Candle', 1, 'A small flame that provides limited light.'),
  (4, 'Clothes, Traveler', 200, 'Sturdy clothing suitable for travel.'),
  (5, 'Hempen Rope', 100, 'A length of useful rope.'),
  (6, 'Rations', 50, 'Preserved food for a day of travel.'),
  (7, 'Torch', 1, 'A portable source of light.'),
  (8, 'Waterskin', 20, 'A container for carrying water.'),
  (9, 'Leather Armor', 1000, 'Flexible body armor offering modest protection.'),
  (10, 'Chain Mail', 7500, 'Heavy interlocking armor offering strong protection.'),
  (11, 'Shield', 1000, 'A carried defensive panel.'),
  (12, 'Club', 10, 'A simple blunt weapon.'),
  (13, 'Dagger', 200, 'A small, light blade.'),
  (14, 'Greatclub', 200, 'A large, heavy blunt weapon.'),
  (15, 'Handaxe', 500, 'A small versatile axe.'),
  (16, 'Light Hammer', 200, 'A compact hammer useful for throwing or striking.'),
  (17, 'Mace', 500, 'A balanced weapon with a heavy striking head.'),
  (18, 'Quarterstaff', 20, 'A long wooden staff used in combat.'),
  (19, 'Sickle', 100, 'A curved farming blade adapted for combat.'),
  (20, 'Spear', 100, 'A versatile polearm usable at close or short range.'),
  (21, 'Longsword', 1500, 'A classic one-handed military blade.'),
  (22, 'Shortsword', 1000, 'A light, quick military blade.'),
  (23, 'Greatsword', 5000, 'A large two-handed blade.'),
  (24, 'Rapier', 2500, 'A precise, light thrusting blade.'),
  (25, 'Shortbow', 2500, 'A compact ranged weapon.'),
  (26, 'Longbow', 5000, 'A powerful ranged weapon.'),
  (27, 'Crossbow, Light', 2500, 'A compact mechanical ranged weapon.'),
  (28, 'Crossbow, Heavy', 5000, 'A heavy mechanical ranged weapon.'),
  (29, 'Sling', 10, 'A simple ranged weapon that launches ammunition.'),
  (30, 'Arrows', 100, 'A bundle of ammunition for bows.'),
  (31, 'Bolts', 100, 'A bundle of ammunition for crossbows.'),
  (32, 'Holy Symbol', 500, 'A sacred focus for a divine caster.'),
  (33, 'Arcane Focus', 500, 'A tool used to channel arcane magic.'),
  (34, 'Druidic Focus', 500, 'A natural item used to channel druidic magic.'),
  (35, 'Thieves’ Tools', 2500, 'Simple tools for locks and delicate mechanisms.');

INSERT IGNORE INTO Equipment (i_id, type) VALUES
  (1, 'Gear'), (2, 'Gear'), (3, 'Gear'), (4, 'Gear'),
  (5, 'Gear'), (6, 'Consumable'), (7, 'Gear'), (8, 'Gear'),
  (9, 'Armor'), (10, 'Armor'), (11, 'Armor'),
  (12, 'Weapon'), (13, 'Weapon'), (14, 'Weapon'), (15, 'Weapon'),
  (16, 'Weapon'), (17, 'Weapon'), (18, 'Weapon'), (19, 'Weapon'),
  (20, 'Weapon'), (21, 'Weapon'), (22, 'Weapon'), (23, 'Weapon'),
  (24, 'Weapon'), (25, 'Weapon'), (26, 'Weapon'), (27, 'Weapon'),
  (28, 'Weapon'), (29, 'Weapon'), (30, 'Ammunition'),
  (31, 'Ammunition'), (32, 'Spell Focus'), (33, 'Spell Focus'),
  (34, 'Spell Focus'), (35, 'Tool');

INSERT IGNORE INTO Weapon (i_id, damage, armor, effect) VALUES
  (12, 4, 0, 'Bludgeoning'),
  (13, 4, 0, 'Piercing'),
  (14, 8, 0, 'Bludgeoning'),
  (15, 6, 0, 'Slashing'),
  (16, 4, 0, 'Bludgeoning'),
  (17, 6, 0, 'Bludgeoning'),
  (18, 6, 0, 'Bludgeoning'),
  (19, 4, 0, 'Slashing'),
  (20, 6, 0, 'Piercing'),
  (21, 8, 0, 'Slashing'),
  (22, 6, 0, 'Piercing'),
  (23, 10, 0, 'Slashing'),
  (24, 8, 0, 'Piercing'),
  (25, 6, 0, 'Piercing'),
  (26, 8, 0, 'Piercing'),
  (27, 8, 0, 'Piercing'),
  (28, 10, 0, 'Piercing'),
  (29, 4, 0, 'Bludgeoning');

COMMIT;
