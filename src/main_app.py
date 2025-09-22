#!/usr/bin/env python3
"""
Mahabharat Mini-World Database - CLI Application
Phase 4 - Database Interface

This application provides a command-line interface to interact with the
Mahabharat database. Implements 8 read queries and 6 write operations
using raw SQL with parameterized queries (SQL injection safe).

Requirements: pymysql, tabulate, python-dotenv
Run: python3 src/main_app.py

Credentials: Set DB_HOST, DB_NAME, DB_USER, DB_PASS in a .env file
             (copy .env.example to .env and fill in your values).
"""

import os
import sys
from getpass import getpass

import pymysql

try:
    from tabulate import tabulate
    TABULATE_AVAILABLE = True
except ImportError:
    TABULATE_AVAILABLE = False

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv optional; env vars can be set manually


# ============================================================================
# DATABASE CONNECTION
# ============================================================================

def get_db_connection(db_user, db_pass, db_host, db_name):
    """Establishes a connection to the MySQL database."""
    try:
        connection = pymysql.connect(
            host=db_host,
            user=db_user,
            password=db_pass,
            database=db_name,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False
        )
        print("✓ Database connection successful.")
        return connection
    except pymysql.Error as e:
        print(f"✗ Error connecting to MySQL Database: {e}", file=sys.stderr)
        return None


# ============================================================================
# OUTPUT HELPERS
# ============================================================================

def print_separator(char="=", width=70):
    """Print a visual separator line."""
    print("\n" + char * width)


def print_results(results, title="Results"):
    """
    Pretty-print query results as a formatted table.
    Uses tabulate if available, falls back to key-value format.
    """
    print(f"\n{'─'*70}")
    print(f"  {title}")
    print(f"{'─'*70}")

    if not results:
        print("  (no records found)")
        print(f"{'─'*70}")
        return

    if TABULATE_AVAILABLE:
        headers = list(results[0].keys())
        rows = [list(row.values()) for row in results]
        print(tabulate(rows, headers=headers, tablefmt="rounded_outline",
                       maxcolwidths=30))
    else:
        # Fallback: aligned key-value display
        for idx, row in enumerate(results, 1):
            print(f"\n  [{idx}]")
            for key, value in row.items():
                print(f"    {key:<28} {value}")

    print(f"\n  Total records: {len(results)}")


def print_available(connection, query, label="Available options"):
    """Run a helper query and print results as a compact list."""
    try:
        with connection.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
            if rows:
                values = [list(r.values())[0] for r in rows]
                print(f"  💡 {label}: {', '.join(str(v) for v in values)}")
    except pymysql.Error:
        pass  # hints are non-critical


def validated_input(prompt, valid_values=None, allow_empty=False):
    """
    Ask for input; optionally validate against a list of valid values.
    Returns the stripped string entered by the user.
    """
    while True:
        value = input(prompt).strip()
        if allow_empty and not value:
            return value
        if not value:
            print("  ✗ Input cannot be empty. Please try again.")
            continue
        if valid_values is not None:
            if value not in valid_values:
                print(f"  ✗ Invalid value. Choose from: {', '.join(valid_values)}")
                continue
        return value


# ============================================================================
# READ OPERATIONS (Queries)
# ============================================================================

def query1_warriors_by_kingdom(connection):
    """Query 1: List all warriors from a specific kingdom."""
    print_separator()
    print("  QUERY 1: List Warriors by Kingdom")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Kingdom ORDER BY name",
                    "Available kingdoms")
    kingdom_name = validated_input("\nEnter kingdom name: ")

    sql = """
        SELECT
            w.name          AS warrior_name,
            w.title,
            w.age,
            w.status,
            w.classification,
            k.name          AS kingdom,
            k.capital_city
        FROM Warrior w
        LEFT JOIN Kingdom k ON w.kingdom_id = k.id
        WHERE k.name = %s
        ORDER BY w.status, w.name
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (kingdom_name,))
            results = cursor.fetchall()
            print_results(results, f"Warriors from '{kingdom_name}'")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query2_warrior_astras(connection):
    """Query 2: Show all astras (divine weapons) known by a specific warrior."""
    print_separator()
    print("  QUERY 2: Warrior's Astras (Divine Weapons)")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nEnter warrior name: ")

    sql = """
        SELECT
            w.name      AS warrior,
            a.name      AS astra_name,
            a.type      AS astra_type,
            a.description
        FROM Warrior w
        JOIN Warrior_Astra wa ON w.id = wa.warrior_id
        JOIN Astra a ON wa.astra_id = a.id
        WHERE w.name = %s
        ORDER BY a.type, a.name
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (warrior_name,))
            results = cursor.fetchall()
            print_results(results, f"Astras known by '{warrior_name}'")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query3_battle_formations(connection):
    """Query 3: Show vyuhas (formations) deployed in a specific battle."""
    print_separator()
    print("  QUERY 3: Battle Formations (Vyuhas) Deployed")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Battle ORDER BY date",
                    "Available battles")
    battle_name = validated_input("\nEnter battle name: ")

    sql = """
        SELECT
            b.name              AS battle,
            b.date              AS battle_date,
            f.name              AS faction,
            v.name              AS vyuha,
            v.complexity_level,
            w.name              AS commander
        FROM Commander_Deploys_Vyuha cdv
        JOIN Battle b   ON cdv.battle_id    = b.id
        JOIN Faction f  ON cdv.faction_id   = f.id
        JOIN Vyuha v    ON cdv.vyuha_id     = v.id
        JOIN Warrior w  ON cdv.commander_id = w.id
        WHERE b.name = %s
        ORDER BY f.name, v.complexity_level DESC
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (battle_name,))
            results = cursor.fetchall()
            print_results(results, f"Formations in '{battle_name}'")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query4_astra_duels(connection):
    """Query 4: Show all astra usages in battles (duels)."""
    print_separator()
    print("  QUERY 4: Astra Usage in Duels")
    print_separator()

    sql = """
        SELECT
            b.name          AS battle,
            attacker.name   AS attacker,
            defender.name   AS defender,
            a.name          AS astra_used,
            a.type          AS astra_type
        FROM Uses_Astra_In_Duel uad
        JOIN Battle b               ON uad.battle_id    = b.id
        JOIN Warrior attacker       ON uad.attacker_id  = attacker.id
        JOIN Warrior defender       ON uad.defender_id  = defender.id
        JOIN Astra a                ON uad.astra_id     = a.id
        ORDER BY b.date, attacker.name
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql)
            results = cursor.fetchall()
            print_results(results, "All Astra Duels")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query5_maharathi_warriors(connection):
    """Query 5: List all Maharathi warriors with their elite abilities."""
    print_separator()
    print("  QUERY 5: Maharathi Warriors (Elite Class)")
    print_separator()

    sql = """
        SELECT
            w.name                          AS warrior,
            w.title,
            w.age,
            w.status,
            m.mastery_of_all_astras,
            k.name                          AS kingdom,
            COUNT(DISTINCT wa.astra_id)     AS total_astras_known
        FROM Maharathi m
        JOIN Warrior w      ON m.warrior_id    = w.id
        LEFT JOIN Kingdom k ON w.kingdom_id    = k.id
        LEFT JOIN Warrior_Astra wa ON w.id     = wa.warrior_id
        GROUP BY w.id, w.name, w.title, w.age, w.status,
                 m.mastery_of_all_astras, k.name
        ORDER BY m.mastery_of_all_astras DESC, total_astras_known DESC
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql)
            results = cursor.fetchall()
            print_results(results, "Maharathi Warriors")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query6_warrior_skills(connection):
    """Query 6: Show all skills of a specific warrior."""
    print_separator()
    print("  QUERY 6: Warrior Skills")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nEnter warrior name: ")

    sql = """
        SELECT
            w.name          AS warrior,
            w.classification,
            ws.skill_name
        FROM Warrior w
        JOIN Warrior_Skills ws ON w.id = ws.warrior_id
        WHERE w.name = %s
        ORDER BY ws.skill_name
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (warrior_name,))
            results = cursor.fetchall()
            print_results(results, f"Skills of '{warrior_name}'")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query7_faction_summary(connection):
    """Query 7: Show faction summary with warrior counts and battle victories."""
    print_separator()
    print("  QUERY 7: Faction Summary")
    print_separator()

    sql = """
        SELECT
            f.name                                                          AS faction,
            f.allegiance,
            COUNT(DISTINCT k.id)                                            AS total_kingdoms,
            COUNT(DISTINCT w.id)                                            AS total_warriors,
            COUNT(DISTINCT CASE WHEN w.status = 'active'  THEN w.id END)   AS active_warriors,
            COUNT(DISTINCT CASE WHEN w.status = 'fallen'  THEN w.id END)   AS fallen_warriors,
            COUNT(DISTINCT CASE WHEN w.status = 'retired' THEN w.id END)   AS retired_warriors,
            COUNT(DISTINCT b.id)                                            AS battles_won
        FROM Faction f
        LEFT JOIN Kingdom k ON f.id = k.faction_id
        LEFT JOIN Warrior w ON k.id = w.kingdom_id
        LEFT JOIN Battle b  ON f.id = b.victor_faction
        GROUP BY f.id, f.name, f.allegiance
        ORDER BY total_warriors DESC
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql)
            results = cursor.fetchall()
            print_results(results, "Faction Summary")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


def query8_warrior_full_profile(connection):
    """
    Query 8 (BONUS): Show a warrior's complete profile including
    astras, skills, and boons/curses in a single enriched view.
    Uses subqueries + GROUP_CONCAT for a comprehensive snapshot.
    """
    print_separator()
    print("  QUERY 8: Full Warrior Profile (Bonus Query)")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nEnter warrior name: ")

    sql = """
        SELECT
            w.name                                          AS warrior,
            w.title,
            w.age,
            w.status,
            w.classification,
            k.name                                          AS kingdom,
            c.name                                          AS chariot,
            c.status                                        AS chariot_status,
            (SELECT GROUP_CONCAT(a.name ORDER BY a.name SEPARATOR ', ')
             FROM Warrior_Astra wa
             JOIN Astra a ON wa.astra_id = a.id
             WHERE wa.warrior_id = w.id)                   AS astras,
            (SELECT GROUP_CONCAT(ws.skill_name ORDER BY ws.skill_name SEPARATOR ', ')
             FROM Warrior_Skills ws
             WHERE ws.warrior_id = w.id)                   AS skills,
            (SELECT GROUP_CONCAT(bc.name ORDER BY bc.name SEPARATOR ', ')
             FROM Boon_Curse bc
             WHERE bc.warrior_id = w.id)                   AS boons_curses
        FROM Warrior w
        LEFT JOIN Kingdom k ON w.kingdom_id = k.id
        LEFT JOIN Chariot c ON w.chariot_id = c.id
        WHERE w.name = %s
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (warrior_name,))
            results = cursor.fetchall()
            print_results(results, f"Full Profile: '{warrior_name}'")
    except pymysql.Error as e:
        print(f"  ✗ Query error: {e}", file=sys.stderr)


# ============================================================================
# WRITE OPERATIONS (INSERT, UPDATE, DELETE)
# ============================================================================

def insert_new_warrior(connection):
    """INSERT Operation: Add a new warrior to the database."""
    print_separator()
    print("  INSERT: Add New Warrior")
    print_separator()

    name = validated_input("Warrior name: ")

    age_input = input("Age (press Enter to skip): ").strip()
    age = int(age_input) if age_input.isdigit() else None

    new_status = validated_input(
        "Status [active/fallen/retired] (default: active): ",
        valid_values=['active', 'fallen', 'retired', ''],
        allow_empty=True
    ) or 'active'

    dob_input = input("Date of birth (YYYY-MM-DD, press Enter to skip): ").strip()
    dob = dob_input if dob_input else None

    classification = input("Classification (e.g., Maharathi, Atirathi, Rathi): ").strip() or None
    title = input("Title: ").strip() or None

    print_available(connection,
                    "SELECT name FROM Kingdom ORDER BY name",
                    "Available kingdoms")
    kingdom_name = input("Kingdom name (press Enter to skip): ").strip()

    print_available(connection,
                    "SELECT name FROM Chariot WHERE status='active' ORDER BY name",
                    "Available chariots")
    chariot_name = input("Chariot name (press Enter to skip): ").strip()

    try:
        with connection.cursor() as cursor:
            kingdom_id = None
            if kingdom_name:
                cursor.execute("SELECT id FROM Kingdom WHERE name = %s", (kingdom_name,))
                kingdom_row = cursor.fetchone()
                if kingdom_row:
                    kingdom_id = kingdom_row['id']
                else:
                    print(f"  ⚠ Kingdom '{kingdom_name}' not found — setting NULL.")

            chariot_id = None
            if chariot_name:
                cursor.execute("SELECT id FROM Chariot WHERE name = %s", (chariot_name,))
                chariot_row = cursor.fetchone()
                if chariot_row:
                    chariot_id = chariot_row['id']
                else:
                    print(f"  ⚠ Chariot '{chariot_name}' not found — setting NULL.")

            sql = """
                INSERT INTO Warrior (name, age, status, dob, classification, title, kingdom_id, chariot_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (name, age, new_status, dob, classification, title,
                                 kingdom_id, chariot_id))
            connection.commit()
            print(f"\n  ✓ Successfully added warrior '{name}' (ID: {cursor.lastrowid})")

    except pymysql.IntegrityError as e:
        connection.rollback()
        print(f"  ✗ Integrity error: warrior '{name}' may already exist. {e}")
    except pymysql.Error as e:
        connection.rollback()
        print(f"  ✗ Error inserting warrior: {e}", file=sys.stderr)


def insert_warrior_skill(connection):
    """INSERT Operation: Add a new skill to a warrior."""
    print_separator()
    print("  INSERT: Add Skill to Warrior")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nWarrior name: ")
    skill_name = validated_input("Skill to add: ")

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM Warrior WHERE name = %s", (warrior_name,))
            warrior = cursor.fetchone()
            if not warrior:
                print(f"  ✗ Warrior '{warrior_name}' not found.")
                return

            sql = "INSERT INTO Warrior_Skills (warrior_id, skill_name) VALUES (%s, %s)"
            cursor.execute(sql, (warrior['id'], skill_name))
            connection.commit()
            print(f"  ✓ Added skill '{skill_name}' to {warrior_name}.")

    except pymysql.IntegrityError:
        connection.rollback()
        print(f"  ✗ Skill '{skill_name}' already exists for {warrior_name}.")
    except pymysql.Error as e:
        connection.rollback()
        print(f"  ✗ Error adding skill: {e}", file=sys.stderr)


def update_warrior_status(connection):
    """UPDATE Operation: Change a warrior's status."""
    print_separator()
    print("  UPDATE: Change Warrior Status")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nWarrior name: ")
    new_status = validated_input(
        "New status [active/fallen/retired]: ",
        valid_values=['active', 'fallen', 'retired']
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE Warrior SET status = %s WHERE name = %s",
                           (new_status, warrior_name))
            if cursor.rowcount == 0:
                print(f"  ✗ No warrior found with name '{warrior_name}'.")
                connection.rollback()
            else:
                connection.commit()
                print(f"  ✓ Updated '{warrior_name}' status → '{new_status}'.")

    except pymysql.Error as e:
        connection.rollback()
        print(f"  ✗ Error updating warrior: {e}", file=sys.stderr)


def update_chariot_status(connection):
    """UPDATE Operation: Change a chariot's operational status."""
    print_separator()
    print("  UPDATE: Change Chariot Status")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Chariot ORDER BY name",
                    "Available chariots")
    chariot_name = validated_input("\nChariot name: ")
    new_status = validated_input(
        "New status [active/destroyed/retired]: ",
        valid_values=['active', 'destroyed', 'retired']
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE Chariot SET status = %s WHERE name = %s",
                           (new_status, chariot_name))
            if cursor.rowcount == 0:
                print(f"  ✗ No chariot found with name '{chariot_name}'.")
                connection.rollback()
            else:
                connection.commit()
                print(f"  ✓ Updated '{chariot_name}' status → '{new_status}'.")

    except pymysql.Error as e:
        connection.rollback()
        print(f"  ✗ Error updating chariot: {e}", file=sys.stderr)


def delete_warrior_skill(connection):
    """DELETE Operation: Remove a skill from a warrior."""
    print_separator()
    print("  DELETE: Remove Warrior Skill")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nWarrior name: ")

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM Warrior WHERE name = %s", (warrior_name,))
            warrior = cursor.fetchone()
            if not warrior:
                print(f"  ✗ Warrior '{warrior_name}' not found.")
                return

            # Show that warrior's current skills before deletion
            cursor.execute(
                "SELECT skill_name FROM Warrior_Skills WHERE warrior_id = %s ORDER BY skill_name",
                (warrior['id'],)
            )
            skills = cursor.fetchall()
            if skills:
                skill_list = [s['skill_name'] for s in skills]
                print(f"  💡 Current skills: {', '.join(skill_list)}")
            else:
                print(f"  ⚠ '{warrior_name}' has no skills to remove.")
                return

        skill_name = validated_input("Skill to remove: ")

        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Warrior_Skills WHERE warrior_id = %s AND skill_name = %s",
                (warrior['id'], skill_name)
            )
            if cursor.rowcount == 0:
                print(f"  ✗ Skill '{skill_name}' not found for '{warrior_name}'.")
                connection.rollback()
            else:
                connection.commit()
                print(f"  ✓ Removed skill '{skill_name}' from {warrior_name}.")

    except pymysql.Error as e:
        connection.rollback()
        print(f"  ✗ Error deleting skill: {e}", file=sys.stderr)


def delete_boon_curse(connection):
    """DELETE Operation: Remove a boon or curse from a warrior."""
    print_separator()
    print("  DELETE: Remove Boon/Curse from Warrior")
    print_separator()

    print_available(connection,
                    "SELECT name FROM Warrior ORDER BY name",
                    "Available warriors")
    warrior_name = validated_input("\nWarrior name: ")

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id FROM Warrior WHERE name = %s", (warrior_name,))
            warrior = cursor.fetchone()
            if not warrior:
                print(f"  ✗ Warrior '{warrior_name}' not found.")
                return

            # Show existing boons/curses for that warrior
            cursor.execute(
                """SELECT bc.name, bcd.type
                   FROM Boon_Curse bc
                   JOIN Boon_Curse_Details bcd ON bc.name = bcd.name
                   WHERE bc.warrior_id = %s
                   ORDER BY bcd.type, bc.name""",
                (warrior['id'],)
            )
            boons = cursor.fetchall()
            if boons:
                bc_list = [f"{b['name']} ({b['type']})" for b in boons]
                print(f"  💡 Current boons/curses: {', '.join(bc_list)}")
            else:
                print(f"  ⚠ '{warrior_name}' has no boons/curses to remove.")
                return

        boon_curse_name = validated_input("Boon/Curse name to remove: ")

        with connection.cursor() as cursor:
            cursor.execute(
                "DELETE FROM Boon_Curse WHERE warrior_id = %s AND name = %s",
                (warrior['id'], boon_curse_name)
            )
            if cursor.rowcount == 0:
                print(f"  ✗ Boon/Curse '{boon_curse_name}' not found for '{warrior_name}'.")
                connection.rollback()
            else:
                connection.commit()
                print(f"  ✓ Removed '{boon_curse_name}' from {warrior_name}.")

    except pymysql.Error as e:
        connection.rollback()
        print(f"  ✗ Error deleting boon/curse: {e}", file=sys.stderr)


# ============================================================================
# MAIN CLI
# ============================================================================

MENU = """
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
  └─────────────────────────────────────────────────────────────────────┘"""

DISPATCH = {
    '1':  query1_warriors_by_kingdom,
    '2':  query2_warrior_astras,
    '3':  query3_battle_formations,
    '4':  query4_astra_duels,
    '5':  query5_maharathi_warriors,
    '6':  query6_warrior_skills,
    '7':  query7_faction_summary,
    '8':  query8_warrior_full_profile,
    '9':  insert_new_warrior,
    '10': insert_warrior_skill,
    '11': update_warrior_status,
    '12': update_chariot_status,
    '13': delete_warrior_skill,
    '14': delete_boon_curse,
}


def main_cli(connection):
    """The main command-line interface loop."""
    try:
        while True:
            print(MENU)
            choice = input("\n  Enter your choice: ").strip().lower()

            if choice == 'q':
                print("\n  👋  Goodbye! Thank you for using Mahabharat DB.\n")
                break
            elif choice in DISPATCH:
                DISPATCH[choice](connection)
            else:
                print("  ✗ Invalid choice. Please enter a number from the menu or 'q' to quit.")
    finally:
        if connection:
            connection.close()
            print("  ✓ Database connection closed.")


# ============================================================================
# ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    # Read credentials from environment variables (set via .env file or shell)
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_NAME = os.getenv("DB_NAME", "mahabharat_db")
    DB_USER = os.getenv("DB_USER", "")
    DB_PASS = os.getenv("DB_PASS", "")

    print_separator()
    print("       MAHABHARAT DATABASE — PHASE 4")
    print_separator()

    # Prompt for credentials if not set via environment
    if not DB_USER:
        DB_USER = input("\n  MySQL username (default: root): ").strip() or "root"
    if not DB_PASS:
        DB_PASS = getpass("  MySQL password: ")

    print(f"\n  Connecting to '{DB_NAME}' on {DB_HOST}...")

    db_conn = get_db_connection(DB_USER, DB_PASS, DB_HOST, DB_NAME)

    if not TABULATE_AVAILABLE:
        print("  ⚠  'tabulate' not installed — output will use fallback format.")
        print("     Run: pip install tabulate")

    if db_conn:
        main_cli(db_conn)
    else:
        print("  ✗ Failed to connect. Exiting.")
        sys.exit(1)
