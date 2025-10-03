#!/usr/bin/env python3
"""
generate_events.py — Synthetic Skirmish Event Log Generator
============================================================
Generates 50,000 realistic skirmish events from the Mahabharat war,
inserting them into the Skirmish_Event table.

Each event represents a single combat interaction:
  - attacker / defender (sampled from real Warrior table)
  - timestamp within the 18-day Kurukshetra campaign
  - damage dealt (drawn from class-weighted distributions)
  - outcome (hit / kill / miss / retreat)

Run AFTER database setup:
    python3 src/generate_events.py

This table powers the window-function analytics in analytics.sql
and the pandas visualizations in analysis.py.
"""

import os
import sys
import random
from datetime import datetime, timedelta

import pymysql

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# ── Configuration ────────────────────────────────────────────────────────────

TOTAL_EVENTS   = 50_000
RANDOM_SEED    = 42          # reproducible output
WAR_START      = datetime(3139, 10, 1, 6, 0, 0)   # dawn of Day 1
WAR_END        = datetime(3139, 10, 18, 18, 0, 0)  # dusk of Day 18
BATCH_SIZE     = 500         # rows per INSERT batch

# Outcome weights per warrior classification
OUTCOME_WEIGHTS = {
    "Maharathi": {"hit": 55, "kill": 25, "miss": 10, "retreat": 10},
    "Atirathi":  {"hit": 45, "kill": 15, "miss": 20, "retreat": 20},
    "Rathi":     {"hit": 35, "kill": 10, "miss": 30, "retreat": 25},
}

# Base damage ranges per classification (Gaussian, clipped to [1, 500])
DAMAGE_PARAMS = {
    "Maharathi": (180, 60),   # (mean, std)
    "Atirathi":  (110, 45),
    "Rathi":     ( 60, 30),
}


# ── DDL — Skirmish_Event table ───────────────────────────────────────────────

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS Skirmish_Event (
    id            BIGINT       AUTO_INCREMENT PRIMARY KEY,
    attacker_id   INT          NOT NULL,
    defender_id   INT          NOT NULL,
    battle_day    TINYINT      NOT NULL COMMENT '1–18 = Kurukshetra, 0 = Virata',
    event_ts      DATETIME     NOT NULL,
    damage_dealt  SMALLINT     UNSIGNED NOT NULL DEFAULT 0,
    outcome       ENUM('hit','kill','miss','retreat') NOT NULL,
    INDEX idx_se_attacker  (attacker_id),
    INDEX idx_se_defender  (defender_id),
    INDEX idx_se_event_ts  (event_ts),
    INDEX idx_se_day       (battle_day),
    FOREIGN KEY (attacker_id) REFERENCES Warrior(id) ON DELETE CASCADE,
    FOREIGN KEY (defender_id) REFERENCES Warrior(id) ON DELETE CASCADE
) ENGINE=InnoDB COMMENT='Synthetic skirmish event log — 50k rows for analytics';
"""


# ── Helpers ───────────────────────────────────────────────────────────────────

def random_ts(day: int) -> datetime:
    """Return a random timestamp within a battle day (6 AM – 6 PM)."""
    base = WAR_START + timedelta(days=day - 1)
    return base + timedelta(seconds=random.randint(0, 12 * 3600))


def sample_damage(classification: str) -> int:
    mean, std = DAMAGE_PARAMS.get(classification, (60, 30))
    val = int(random.gauss(mean, std))
    return max(1, min(500, val))


def sample_outcome(classification: str) -> str:
    weights = OUTCOME_WEIGHTS.get(classification, OUTCOME_WEIGHTS["Rathi"])
    outcomes, wts = zip(*weights.items())
    return random.choices(outcomes, weights=wts, k=1)[0]


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    random.seed(RANDOM_SEED)

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_NAME = os.getenv("DB_NAME", "mahabharat_db")
    DB_USER = os.getenv("DB_USER", "") or input("MySQL username (default: root): ").strip() or "root"
    DB_PASS = os.getenv("DB_PASS", "") or __import__("getpass").getpass("MySQL password: ")

    conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=DB_NAME, cursorclass=pymysql.cursors.DictCursor,
                           autocommit=False)
    print("✓ Connected.")

    with conn.cursor() as cur:
        # Create table
        cur.execute(CREATE_TABLE_SQL)
        conn.commit()
        print("✓ Skirmish_Event table ready.")

        # Load all warriors with their classification
        cur.execute("SELECT id, name, classification FROM Warrior")
        warriors = cur.fetchall()

    if not warriors:
        print("✗ No warriors found. Run setup_database.sh first.")
        sys.exit(1)

    # Build lookup: id → classification
    warrior_ids = [w["id"] for w in warriors]
    class_map   = {w["id"]: w["classification"] for w in warriors}

    print(f"  Generating {TOTAL_EVENTS:,} events across 18 battle days...")

    rows = []
    battle_days = list(range(1, 19))   # Day 1–18

    for _ in range(TOTAL_EVENTS):
        attacker_id = random.choice(warrior_ids)
        # defender ≠ attacker
        defender_id = random.choice([w for w in warrior_ids if w != attacker_id])

        day         = random.choice(battle_days)
        event_ts    = random_ts(day)
        cls         = class_map.get(attacker_id, "Rathi")
        damage      = sample_damage(cls)
        outcome     = sample_outcome(cls)

        rows.append((attacker_id, defender_id, day, event_ts, damage, outcome))

    # Batch insert
    insert_sql = """
        INSERT INTO Skirmish_Event
            (attacker_id, defender_id, battle_day, event_ts, damage_dealt, outcome)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    inserted = 0
    with conn.cursor() as cur:
        for start in range(0, len(rows), BATCH_SIZE):
            batch = rows[start : start + BATCH_SIZE]
            cur.executemany(insert_sql, batch)
            inserted += len(batch)
            if inserted % 5000 == 0:
                print(f"  ... {inserted:,} / {TOTAL_EVENTS:,} inserted")

        conn.commit()

    print(f"\n✓ Done — {inserted:,} skirmish events loaded into Skirmish_Event.")
    print("  You can now run:  python3 src/analysis.py")
    conn.close()


if __name__ == "__main__":
    main()
