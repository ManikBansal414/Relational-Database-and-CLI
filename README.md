# Mahabharat Mini-World Database - Phase 4

**Topic:** Mahabharat Epic War Database  
**Database Name:** `mahabharat_db`  
**Total Tables:** 18  
**Python Framework:** PyMySQL + Tabulate  
**Interface:** Command Line Interface (CLI)

**📂 Project Resources:** [Google Drive - Complete Project Files](https://drive.google.com/file/d/15COvdCV_tTcwZE2tKWRSXLRQd3SCEMY8/view?usp=sharing)

---

##  Complete Setup Guide

### **Prerequisites**

1. **MySQL Server** installed and running
2. **Python 3.6+** installed
3. **MySQL credentials** (username and password for your MySQL server)

### **Step 1: Install Python Dependencies**

```bash
cd <project_dir>
pip3 install -r src/requirements.txt
```

Dependencies installed:
- `pymysql` — MySQL driver
- `tabulate` — formatted table output
- `python-dotenv` — credential management via `.env` file

---

### **Step 2: Configure Credentials**

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```
DB_HOST=localhost
DB_NAME=mahabharat_db
DB_USER=root
DB_PASS=your_mysql_password_here
```

> ⚠️ **Never commit `.env` to version control.** It is listed in `.gitignore`.

If no `.env` is provided, the app will prompt for credentials at startup.

---

### **Step 3: Database Setup (Choose ONE method)**

#### **Method A: Automated Setup (RECOMMENDED) ✅**

```bash
cd <project_dir>/src
./setup_database.sh
```

**This script will:**
- ✅ Drop existing database (if any)
- ✅ Create fresh `mahabharat_db` database
- ✅ Load schema (create 18 tables)
- ✅ Populate data (warriors, factions, battles, etc.)
- ✅ Verify setup with data counts
- ✅ Display sample warriors

**Expected Output:**
```
==================================================================
     MAHABHARAT DATABASE - AUTOMATED SETUP
==================================================================

Step 1/5: Dropping existing database (if any)...
✓ Old database dropped

Step 2/5: Creating fresh database...
✓ Database 'mahabharat_db' created

Step 3/5: Loading schema (creating 18 tables)...
✓ Schema loaded successfully

Step 4/5: Populating data...
✓ Data populated successfully

Step 5/5: Verifying database...

Tables created:
+-------------------------+
| Tables_in_mahabharat_db |
+-------------------------+
| Army_Unit               |
| Astra                   |
| Atirathi                |
| Battle                  |
| Boon_Curse              |
| Boon_Curse_Details      |
| Chariot                 |
| Commander_Deploys_Vyuha |
| Faction                 |
| Kingdom                 |
| Maharathi               |
| Rathi                   |
| Unit_Details            |
| Uses_Astra_In_Duel      |
| Vyuha                   |
| Warrior                 |
| Warrior_Astra           |
| Warrior_Skills          |
+-------------------------+

Data counts:
+------------+-------+
| Table_Name | Count |
+------------+-------+
| Warriors   |    15 |
| Factions   |     3 |
| Kingdoms   |     6 |
| Battles    |     7 |
| Astras     |     9 |
| Vyuhas     |     7 |
+------------+-------+

✓ DATABASE SETUP COMPLETE!
```

---

#### **Method B: Manual Setup**

**Step 1: Drop and Create Database**
```bash
mysql -u root -p -e "DROP DATABASE IF EXISTS mahabharat_db; CREATE DATABASE mahabharat_db;"
```

**Step 2: Load Schema**
```bash
mysql -u root -p mahabharat_db < <project_dir>/src/schema.sql
```

**Step 3: Populate Data**
```bash
mysql -u root -p mahabharat_db < <project_dir>/src/populate.sql
```

**Step 4: Verify Setup**
```bash
mysql -u root -p mahabharat_db -e "SHOW TABLES;"
mysql -u root -p mahabharat_db -e "SELECT COUNT(*) FROM Warrior;"
```

---

### **Step 4: Verify Installation**

Manually check in MySQL:

```bash
mysql -u root -p mahabharat_db
```

Inside MySQL, run:
```sql
-- Show all tables (should be 18)
SHOW TABLES;

-- Check data counts
SELECT 'Warriors' as Table_Name, COUNT(*) as Count FROM Warrior
UNION ALL SELECT 'Factions', COUNT(*) FROM Faction
UNION ALL SELECT 'Kingdoms', COUNT(*) FROM Kingdom
UNION ALL SELECT 'Battles', COUNT(*) FROM Battle
UNION ALL SELECT 'Astras', COUNT(*) FROM Astra;

-- View sample warriors
SELECT name, age, status, classification FROM Warrior LIMIT 5;

-- Exit MySQL
EXIT;
```

**Expected Counts:**
- Warriors: 15
- Factions: 3
- Kingdoms: 6
- Battles: 7
- Astras: 9
- Vyuhas: 7

---

## 🖥️ Running the Application

### **Start the Python Application**

```bash
cd <project_dir>/src
python3 main_app.py
```

**The application will:**
1. Load credentials from `.env` (or prompt if not set)
2. Connect to MySQL
3. Display a menu with 14 operations (8 READ + 6 WRITE)
4. Show **available options** (kingdoms, warriors, etc.) as hints before each prompt

**Menu:**
```
  ┌─────────────────────────────────────────────────────────────────────┐
  │              MAHABHARAT MINI-WORLD DATABASE  (Phase 4)              │
  ├──────────────────────────────┬──────────────────────────────────────┤
  │  📖  READ OPERATIONS         │  ✏️  WRITE OPERATIONS                 │
  ├──────────────────────────────┼──────────────────────────────────────┤
  │  1. Warriors by kingdom      │  9.  INSERT — Add new warrior         │
  │  2. Warrior's astras         │  10. INSERT — Add skill to warrior    │
  │  3. Battle formations        │  11. UPDATE — Change warrior status   │
  │  4. Astra usage in duels     │  12. UPDATE — Change chariot status   │
  │  5. Maharathi warriors       │  13. DELETE — Remove warrior skill    │
  │  6. Warrior skills           │  14. DELETE — Remove boon/curse       │
  │  7. Faction summary          │                                       │
  │  8. Full warrior profile ★   │                                       │
  ├──────────────────────────────┴──────────────────────────────────────┤
  │  q. Quit                                                            │
  └─────────────────────────────────────────────────────────────────────┘
```

---

## 📊 Database Schema Details

### **18 Tables Overview**

#### **Core Entity Tables**

1. **Faction** - Three main factions (Pandavas, Kauravas, Neutral)
   - Columns: `id`, `name`, `allegiance`

2. **Kingdom** - Six kingdoms aligned with factions
   - Columns: `id`, `name`, `capital_city`, `faction_id`
   - Foreign Key: `faction_id` → `Faction(id)`

3. **Warrior** - 15 warriors (main characters)
   - Columns: `id`, `name`, `age`, `status`, `dob`, `classification`, `title`, `kingdom_id`, `chariot_id`
   - Foreign Keys: `kingdom_id` → `Kingdom(id)`, `chariot_id` → `Chariot(id)`
   - Status: `active`, `fallen`, `retired`

4. **Chariot** - War chariots
   - Columns: `id`, `name`, `status`, `armour_type`, `horse_count`

5. **Astra** - Divine weapons
   - Columns: `id`, `name`, `type`, `description`

6. **Vyuha** - Battle formations
   - Columns: `id`, `name`, `complexity_level`, `description`

7. **Battle** - Major battles
   - Columns: `id`, `name`, `date`, `victor_faction`

#### **Relationship Tables**

8. **Unit_Details** - Military unit types
9. **Army_Unit** - Kingdom's army units
10. **Boon_Curse_Details** - Boon/curse definitions
11. **Boon_Curse** - Warrior's boons/curses
12. **Warrior_Astra** - Many-to-many: Warriors ↔ Astras
13. **Warrior_Skills** - Warrior skills
14. **Commander_Deploys_Vyuha** - Formation deployments in battles
15. **Uses_Astra_In_Duel** - Weapon usage in battles

#### **ISA Hierarchy Tables (Warrior Classifications)**

16. **Maharathi** - Elite warriors (9 warriors)
17. **Atirathi** - Skilled warriors (6 warriors)
18. **Rathi** - Standard warriors

---

## 🎯 Functional Requirements Implementation

### **📖 READ OPERATIONS (8 Queries)**

#### **Query 1: List Warriors by Kingdom**

**Description:** Lists all warriors belonging to a specific kingdom with their details.

**SQL Query:**
```sql
SELECT w.name, w.title, w.age, w.status, w.classification, 
       k.name AS kingdom, k.capital_city
FROM Warrior w
JOIN Kingdom k ON w.kingdom_id = k.id
WHERE k.name = %s;
```

**Example Input:** `Indraprastha`

**Expected Output:**
```
Yudhishthira | Dharmaraja | 91 | retired | Maharathi | Indraprastha | Indraprastha City
Bhima        | Vrikodara  | 90 | retired | Maharathi | Indraprastha | Indraprastha City
Arjuna       | Savyasachi | 89 | retired | Maharathi | Indraprastha | Indraprastha City
...
```

---

#### **Query 2: Show Warrior's Astras**

**Description:** Lists all divine weapons (astras) known by a specific warrior.

**SQL Query:**
```sql
SELECT a.name, a.type, a.description
FROM Astra a
JOIN Warrior_Astra wa ON a.id = wa.astra_id
JOIN Warrior w ON wa.warrior_id = w.id
WHERE w.name = %s;
```

**Example Input:** `Arjuna`

**Expected Output:**
```
Brahmastra     | Celestial | Most powerful weapon
Pashupatastra  | Divine    | Weapon of Lord Shiva
Agneyastra     | Elemental | Fire weapon
...
```

---

#### **Query 3: Show Battle Formations (Vyuhas)**

**Description:** Displays battle formations deployed in a specific battle.

**SQL Query:**
```sql
SELECT b.name AS battle, f.name AS faction, v.name AS vyuha, 
       v.complexity_level, w.name AS commander
FROM Commander_Deploys_Vyuha cdv
JOIN Battle b ON cdv.battle_id = b.id
JOIN Faction f ON cdv.faction_id = f.id
JOIN Vyuha v ON cdv.vyuha_id = v.id
JOIN Warrior w ON cdv.commander_id = w.id
WHERE b.name = %s;
```

**Example Input:** `Kurukshetra Day 13`

**Expected Output:**
```
Kurukshetra Day 13 | Kauravas | Chakravyuha | 9 | Drona
```

---

#### **Query 4: Show Astra Usage in Duels**

**Description:** Shows all instances of divine weapons being used in combat.

**SQL Query:**
```sql
SELECT b.name AS battle, w1.name AS attacker, w2.name AS defender, 
       a.name AS astra, a.type
FROM Uses_Astra_In_Duel uad
JOIN Battle b ON uad.battle_id = b.id
JOIN Warrior w1 ON uad.attacker_id = w1.id
JOIN Warrior w2 ON uad.defender_id = w2.id
JOIN Astra a ON uad.astra_id = a.id;
```

**Expected Output:**
```
Kurukshetra Day 17 | Arjuna | Karna | Anjalika | Celestial
Kurukshetra Day 14 | Karna  | Arjuna | Vasavi Shakti | Divine
...
```

---

#### **Query 5: List Maharathi Warriors**

**Description:** Lists elite Maharathi class warriors with their abilities.

**SQL Query:**
```sql
SELECT w.name, w.title, m.mastery_of_all_astras, k.name AS kingdom, 
       COUNT(wa.astra_id) AS total_astras
FROM Maharathi m
JOIN Warrior w ON m.warrior_id = w.id
LEFT JOIN Kingdom k ON w.kingdom_id = k.id
LEFT JOIN Warrior_Astra wa ON w.id = wa.warrior_id
GROUP BY w.id, w.name, w.title, m.mastery_of_all_astras, k.name;
```

**Expected Output:**
```
Arjuna  | Savyasachi  | 1 | Indraprastha | 5
Bhishma | Grandsire   | 1 | Hastinapura  | 3
Karna   | Suryaputra  | 1 | Anga         | 4
...
```

---

#### **Query 6: Show Warrior Skills**

**Description:** Displays all skills possessed by a specific warrior.

**SQL Query:**
```sql
SELECT w.name AS warrior, w.classification, ws.skill_name
FROM Warrior w
JOIN Warrior_Skills ws ON w.id = ws.warrior_id
WHERE w.name = %s;
```

**Example Input:** `Bhima`

**Expected Output:**
```
Bhima | Maharathi | Mace Fighting
Bhima | Maharathi | Wrestling
Bhima | Maharathi | Hand-to-Hand Combat
```

---

#### **Query 7: Show Faction Summary**

**Description:** Comprehensive statistics for each faction.

**SQL Query:**
```sql
SELECT f.name AS faction, 
       COUNT(DISTINCT k.id) AS total_kingdoms,
       COUNT(DISTINCT w.id) AS total_warriors,
       SUM(CASE WHEN w.status = 'active' THEN 1 ELSE 0 END) AS active_warriors,
       SUM(CASE WHEN w.status = 'fallen' THEN 1 ELSE 0 END) AS fallen_warriors,
       COUNT(DISTINCT b.id) AS battles_won
FROM Faction f
LEFT JOIN Kingdom k ON f.id = k.faction_id
LEFT JOIN Warrior w ON k.id = w.kingdom_id
LEFT JOIN Battle b ON f.id = b.victor_faction
GROUP BY f.id, f.name;
```

**Expected Output:**
```
Pandavas | 3 | 8 | 1 | 2 | 5
Kauravas | 2 | 4 | 0 | 3 | 2
Neutral  | 1 | 3 | 2 | 0 | 0
```

---

#### **Query 8: Full Warrior Profile (Bonus)**

**Description:** Returns a warrior's complete profile — attributes, astras, skills, and boons/curses — in a single enriched view using subqueries and `GROUP_CONCAT`.

**SQL Query:**
```sql
SELECT w.name, w.title, w.age, w.status, w.classification,
       k.name AS kingdom, c.name AS chariot, c.status AS chariot_status,
       (SELECT GROUP_CONCAT(a.name ORDER BY a.name SEPARATOR ', ')
        FROM Warrior_Astra wa JOIN Astra a ON wa.astra_id = a.id
        WHERE wa.warrior_id = w.id) AS astras,
       (SELECT GROUP_CONCAT(ws.skill_name ORDER BY ws.skill_name SEPARATOR ', ')
        FROM Warrior_Skills ws WHERE ws.warrior_id = w.id) AS skills,
       (SELECT GROUP_CONCAT(bc.name ORDER BY bc.name SEPARATOR ', ')
        FROM Boon_Curse bc WHERE bc.warrior_id = w.id) AS boons_curses
FROM Warrior w
LEFT JOIN Kingdom k ON w.kingdom_id = k.id
LEFT JOIN Chariot c ON w.chariot_id = c.id
WHERE w.name = %s;
```

**Example Input:** `Arjuna`

**Example Output:**
```
warrior        : Arjuna
title          : Savyasachi
age            : 89
status         : retired
classification : Maharathi
kingdom        : Indraprastha
chariot        : Gandiva Chariot
chariot_status : active
astras         : Agneyastra, Brahmastra, Pashupatastra, Varunastra, Vayavastra
skills         : Archery, Chariot Warfare, Concentration
boons_curses   : Pashupatastra Boon
```

---

### **✏️ WRITE OPERATIONS (6 Operations)**

#### **Operation 9: INSERT - Add New Warrior**

**Description:** Inserts a new warrior into the database.

**SQL Query:**
```sql
INSERT INTO Warrior (name, age, status, dob, classification, title, kingdom_id, chariot_id)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
```

**Example Input:**
```
Name: Satyaki
Age: 45
Status: active
DOB: 1980-06-15
Classification: Maharathi
Title: Yadava Warrior
Kingdom: Indraprastha
Chariot: Devadatta
```

---

#### **Operation 10: INSERT - Add Skill to Warrior**

**Description:** Associates a new skill with an existing warrior.

**SQL Query:**
```sql
INSERT INTO Warrior_Skills (warrior_id, skill_name)
VALUES ((SELECT id FROM Warrior WHERE name = %s), %s);
```

**Example Input:**
```
Warrior: Arjuna
Skill: Meditation
```

---

#### **Operation 11: UPDATE - Change Warrior Status**

**Description:** Updates a warrior's status (active/fallen/retired).

**SQL Query:**
```sql
UPDATE Warrior
SET status = %s
WHERE name = %s;
```

**Example Input:**
```
Warrior: Nakula
New Status: fallen
```

---

#### **Operation 12: UPDATE - Change Chariot Status**

**Description:** Updates a chariot's operational status.

**SQL Query:**
```sql
UPDATE Chariot
SET status = %s
WHERE name = %s;
```

**Example Input:**
```
Chariot: Nandaka
New Status: destroyed
```

---

#### **Operation 13: DELETE - Remove Warrior Skill**

**Description:** Removes a skill from a warrior.

**SQL Query:**
```sql
DELETE FROM Warrior_Skills
WHERE warrior_id = (SELECT id FROM Warrior WHERE name = %s)
  AND skill_name = %s;
```

**Example Input:**
```
Warrior: Bhima
Skill: Wrestling
```

---

#### **Operation 14: DELETE - Remove Boon/Curse**

**Description:** Removes a boon or curse from a warrior.

**SQL Query:**
```sql
DELETE FROM Boon_Curse
WHERE warrior_id = (SELECT id FROM Warrior WHERE name = %s)
  AND name = %s;
```

**Example Input:**
```
Warrior: Karna
Boon/Curse: Kavach-Kundal
```

---

## 🎥 Video Demonstration Guide

### **Setup: Two Terminals Side-by-Side**

#### **Terminal 1 (LEFT): MySQL Client**
```bash
mysql -u root -p mahabharat_db
```

Keep this terminal open for running BEFORE/AFTER verification queries.

#### **Terminal 2 (RIGHT): Python Application**
```bash
cd <project_dir>/src
python3 main_app.py
```

Keep this terminal open for executing database operations.

---

### **Demo Flow (5 minutes maximum)**

#### **Part 1: Introduction (30 seconds)**

In **Terminal 1 (MySQL)**, show database is ready:
```sql
-- Show all tables
SHOW TABLES;

-- Show data counts
SELECT 'Warriors' as Table_Name, COUNT(*) as Count FROM Warrior
UNION ALL SELECT 'Factions', COUNT(*) FROM Faction
UNION ALL SELECT 'Battles', COUNT(*) FROM Battle;

-- Show sample warriors
SELECT name, age, status FROM Warrior LIMIT 5;
```

**Say:** "I have created the Mahabharat database with 18 tables and populated it with realistic data about the Mahabharat war."

---

#### **Part 2: READ Operations (2 minutes)**

In **Terminal 2 (Python App)**, demonstrate queries 1-8:

**Query 1:** Kingdom = `Indraprastha`  
**Query 2:** Warrior = `Arjuna`  
**Query 3:** Battle = `Kurukshetra Day 13`  
**Query 4:** All duels  
**Query 5:** Maharathi warriors  
**Query 6:** Warrior = `Bhima`  
**Query 7:** Faction summary  
**Query 8:** Full profile of `Karna` (bonus)

**Say:** "These are the 8 read queries demonstrating various JOIN operations, subqueries, and GROUP_CONCAT aggregations."

---

#### **Part 3: WRITE Operations (2.5 minutes)**

For each operation, follow this pattern: **BEFORE → ACTION → AFTER**

**Operation #9: INSERT Warrior**

**Terminal 1 (MySQL) - BEFORE:**
```sql
SELECT * FROM Warrior WHERE name = 'Satyaki';
```
*Expected: Empty set*

**Terminal 2 (Python App) - ACTION:** Choose option `9`, enter Satyaki's details.

**Terminal 1 (MySQL) - AFTER:**
```sql
SELECT * FROM Warrior WHERE name = 'Satyaki';
```
*Expected: Shows new warrior*

---

#### **Part 4: Conclusion (30 seconds)**

**Say:** "I have successfully demonstrated all 8 read queries and 6 write operations with proper BEFORE/AFTER verification using raw SQL executed through my Python CLI application. All foreign key constraints, data integrity rules, parameterized queries, and transaction management are properly implemented."

---

## 📝 Quick Reference Files

### **demo_queries.sql**
Contains one-line BEFORE/AFTER queries for quick copy-paste during demo.

**Usage:**
```bash
cat src/demo_queries.sql
```

---

## 🔧 Troubleshooting

### **Issue: "Can't connect to MySQL server"**

**Solution:**
```bash
# Check MySQL status (Linux/Mac)
sudo systemctl status mysql

# Start MySQL if not running
sudo systemctl start mysql

# On Windows, open Services and start MySQL
```

---

### **Issue: "Access denied for user 'root'"**

**Solution:**
- Verify your MySQL password in `.env`
- Update `DB_PASS` in `.env` to the correct password

---

### **Issue: "Unknown database 'mahabharat_db'"**

**Solution:**
```bash
# Run setup script to create database
cd <project_dir>/src
./setup_database.sh
```

---

### **Issue: "No module named 'pymysql'"**

**Solution:**
```bash
pip3 install -r src/requirements.txt
```

---

### **Issue: Empty results from queries**

**Solution:**
```bash
# Verify data is loaded
mysql -u root -p mahabharat_db -e "SELECT COUNT(*) FROM Warrior;"

# If 0, run populate script
mysql -u root -p mahabharat_db < <project_dir>/src/populate.sql
```

---

### **Issue: Foreign key constraint fails**

**Solution:**
```bash
# Drop and recreate from scratch
cd <project_dir>/src
./setup_database.sh
```

---

## 🔒 Security Features

### **Credential Management**

Credentials are loaded from a `.env` file — never hardcoded in source code:

```ini
# .env
DB_HOST=localhost
DB_NAME=mahabharat_db
DB_USER=root
DB_PASS=your_password_here
```

The `.env` file is gitignored and never committed.

### **SQL Injection Prevention**

All queries use **parameterized queries** with `%s` placeholders:

**✅ CORRECT (Secure):**
```python
kingdom = input("Enter kingdom: ")
query = "SELECT * FROM Warrior WHERE kingdom_id = (SELECT id FROM Kingdom WHERE name = %s)"
cursor.execute(query, (kingdom,))
```

**❌ INCORRECT (Vulnerable):**
```python
kingdom = input("Enter kingdom: ")
query = f"SELECT * FROM Warrior WHERE kingdom_id = (SELECT id FROM Kingdom WHERE name = '{kingdom}')"
cursor.execute(query)
```

---

## 📦 Submission Checklist

Before final submission:

- [ ] `.env` file created with correct MySQL credentials
- [ ] Database setup works (`cd src && ./setup_database.sh` runs successfully)
- [ ] All 18 tables created
- [ ] Data populated (15 warriors, 3 factions, 7 battles, etc.)
- [ ] Python application runs without errors (`python3 src/main_app.py`)
- [ ] All 8 READ queries work correctly
- [ ] All 6 WRITE operations work correctly
- [ ] Demo queries file ready (`src/demo_queries.sql`)
- [ ] Video recorded (under 5 minutes)
- [ ] Video shows BEFORE/AFTER for all write operations
- [ ] Phase 3 PDF included
- [ ] README.md complete and accurate
- [ ] All files organized in proper structure

---

## 📞 Support & Documentation

### **Key Files:**
- `README.md` — Complete documentation (this file)
- `.env.example` — Template for database credentials
- `src/demo_queries.sql` — Quick reference for demo
- `src/setup_database.sh` — Automated database setup
- `src/schema.sql` — Database schema (18 tables)
- `src/populate.sql` — Sample data
- `src/main_app.py` — Python CLI application
- `src/requirements.txt` — Python dependencies

### **Quick Commands:**

**Setup credentials:**
```bash
cp .env.example .env
# edit .env with your MySQL password
```

**Install dependencies:**
```bash
pip3 install -r src/requirements.txt
```

**Reset database:**
```bash
cd <project_dir>/src
./setup_database.sh
```

**Run application:**
```bash
python3 src/main_app.py
```

**Open MySQL client:**
```bash
mysql -u root -p mahabharat_db
```

---

## 📊 Sample Data Summary

### **Warriors (15 total)**
- **Pandavas:** Yudhishthira, Bhima, Arjuna, Nakula, Sahadeva
- **Kauravas:** Duryodhana, Dushasana, Karna
- **Elders:** Bhishma, Drona, Ashwatthama, Kripa
- **Allies:** Abhimanyu, Dhrishtadyumna, Shikhandi

### **Factions (3 total)**
- Pandavas (Dharma and Justice)
- Kauravas (Power and Territory)
- Neutral (Independent)

### **Kingdoms (6 total)**
- Indraprastha (Pandavas)
- Hastinapura (Kauravas)
- Anga (Kauravas)
- Dwarka (Neutral)
- Panchala (Pandavas)
- Matsya (Pandavas)

### **Divine Weapons - Astras (9 total)**
- Brahmastra, Pashupatastra, Agneyastra
- Varunastra, Vayavastra, Narayanastra
- Vasavi Shakti, Sudarshana Chakra, Anjalika

### **Battle Formations - Vyuhas (7 total)**
- Chakravyuha (Complexity: 9)
- Padmavyuha, Garudavyuha, Vajra Vyuha
- Makara Vyuha, Krauncha Vyuha, Sarvatobhadra

### **Battles (7 total)**
- Kurukshetra Day 1 through Day 18
- Virata War

---

## 🎓 Technical Implementation Details

### **Database Features:**
- ✅ Foreign keys with proper `ON DELETE` and `ON UPDATE` actions
- ✅ `NOT NULL` constraints on required fields
- ✅ `UNIQUE` constraints on natural keys (names)
- ✅ `CHECK` constraints on numeric ranges
- ✅ `ENUM` types for status fields
- ✅ `AUTO_INCREMENT` primary keys
- ✅ Proper indexing on foreign keys and frequently queried columns
- ✅ ISA hierarchy implemented via separate classification tables

### **Application Features:**
- ✅ Parameterized queries (SQL injection prevention)
- ✅ Transaction management with explicit `commit()` / `rollback()`
- ✅ Environment-based credential management (`.env` + `python-dotenv`)
- ✅ Tabulate-formatted output (clean ASCII grid tables)
- ✅ Input hints — available options shown before each prompt
- ✅ Validated input — status fields enforce only valid values
- ✅ Dispatch-table menu (extensible, DRY)
- ✅ Bonus Query 8 — full warrior profile with correlated subqueries
- ✅ Error handling with try/except and graceful rollback
- ✅ User-friendly CLI with emoji indicators (✓ ✗ ⚠ 💡)

### **Data Quality:**
- ✅ Realistic Mahabharat-themed data
- ✅ Consistent naming conventions
- ✅ Proper date formats (YYYY-MM-DD)
- ✅ Age ordering maintained
- ✅ Referential integrity maintained throughout

---

## 📂 Additional Resources

### **Google Drive - Complete Project Files**
🔗 **Link:** [https://drive.google.com/file/d/15COvdCV_tTcwZE2tKWRSXLRQd3SCEMY8/view?usp=sharing](https://drive.google.com/file/d/15COvdCV_tTcwZE2tKWRSXLRQd3SCEMY8/view?usp=sharing)

**What's included in the Drive:**
- 📄 Complete source code
- 📊 Database schema and populate scripts
- 🎥 Demo video
- 📝 Phase 3 report
- 📋 All documentation files
- 🔧 Setup scripts and utilities

---

## 🎯 Conclusion

This project successfully implements a complete database system for the Mahabharat Mini-World with:
- **18 normalized tables** following 3NF
- **8 read queries** (7 required + 1 bonus) with JOINs, aggregations, and correlated subqueries
- **6 write operations** (INSERT, UPDATE, DELETE) with transaction management
- **Secure parameterized queries** preventing SQL injection
- **Environment-based credential management** — no hardcoded secrets
- **Tabulate-formatted output** for professional query results
- **Input hints** for an improved user experience
- **Comprehensive error handling** and input validation

All functional requirements have been met and demonstrated through the Python CLI application and raw SQL verification queries.

---

**Good Luck with Your Phase 4 Submission! 🎯**

---

*Last Updated: July 2026*
