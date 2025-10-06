-- ============================================================================
-- analytics.sql  —  Advanced Window Function & CTE Analytics
-- Mahabharat Skirmish Event Log  (50,000 rows)
-- ============================================================================
-- Requires: Skirmish_Event table populated by generate_events.py
-- Run:      mysql -u root -p mahabharat_db < src/analytics.sql
-- ============================================================================

USE mahabharat_db;

-- ============================================================================
-- QUERY A: DENSE_RANK — Top Warriors by Total Damage (All 18 Days)
-- ----------------------------------------------------------------------------
-- Uses DENSE_RANK() to rank warriors by cumulative damage dealt.
-- Mirrors how Uber might rank driver performance by total trips completed.
-- ============================================================================

WITH warrior_damage AS (
    SELECT
        w.name                              AS warrior,
        w.classification,
        COUNT(*)                            AS total_strikes,
        SUM(se.damage_dealt)                AS total_damage,
        ROUND(AVG(se.damage_dealt), 1)      AS avg_damage_per_strike,
        SUM(CASE WHEN se.outcome = 'kill'   THEN 1 ELSE 0 END) AS kills,
        SUM(CASE WHEN se.outcome = 'miss'   THEN 1 ELSE 0 END) AS misses,
        ROUND(
            100.0 * SUM(CASE WHEN se.outcome IN ('hit','kill') THEN 1 ELSE 0 END)
            / COUNT(*), 1
        )                                   AS hit_rate_pct
    FROM Skirmish_Event se
    JOIN Warrior w ON se.attacker_id = w.id
    GROUP BY w.id, w.name, w.classification
),
ranked AS (
    SELECT
        *,
        DENSE_RANK() OVER (ORDER BY total_damage DESC)    AS damage_rank,
        DENSE_RANK() OVER (ORDER BY kills DESC)           AS kill_rank,
        NTILE(20)    OVER (ORDER BY total_damage DESC)    AS damage_ventile  -- top 5% = ventile 1
    FROM warrior_damage
)
SELECT
    damage_rank,
    warrior,
    classification,
    total_strikes,
    total_damage,
    avg_damage_per_strike,
    kills,
    hit_rate_pct,
    CASE WHEN damage_ventile = 1 THEN 'TOP 5%' ELSE '' END AS elite_flag
FROM ranked
ORDER BY damage_rank;


-- ============================================================================
-- QUERY B: LAG() — Day-over-Day Strike Volume Change (Campaign Trend)
-- ----------------------------------------------------------------------------
-- Uses LAG() to compute day-over-day delta in total strikes — equivalent
-- to Uber's "week-over-week trip growth" metric.
-- ============================================================================

WITH daily_volume AS (
    SELECT
        battle_day,
        COUNT(*)                    AS total_strikes,
        SUM(damage_dealt)           AS total_damage,
        ROUND(AVG(damage_dealt), 1) AS avg_damage
    FROM Skirmish_Event
    GROUP BY battle_day
),
with_lag AS (
    SELECT
        battle_day,
        total_strikes,
        total_damage,
        avg_damage,
        LAG(total_strikes)  OVER (ORDER BY battle_day) AS prev_day_strikes,
        LAG(total_damage)   OVER (ORDER BY battle_day) AS prev_day_damage
    FROM daily_volume
)
SELECT
    battle_day,
    total_strikes,
    total_damage,
    avg_damage,
    prev_day_strikes,
    ROUND(
        100.0 * (total_strikes - prev_day_strikes) / NULLIF(prev_day_strikes, 0),
        1
    )                                   AS strike_volume_dod_pct,
    SUM(total_strikes) OVER (
        ORDER BY battle_day
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    )                                   AS cumulative_strikes
FROM with_lag
ORDER BY battle_day;


-- ============================================================================
-- QUERY C: 3-Day Rolling Average Damage (Moving Average)
-- ----------------------------------------------------------------------------
-- Computes a rolling 3-day average damage per battle day — analogous to
-- a 7-day rolling trip or revenue metric used in Uber operations dashboards.
-- ============================================================================

WITH daily_damage AS (
    SELECT
        battle_day,
        SUM(damage_dealt)                                   AS total_damage,
        COUNT(*)                                            AS strike_count
    FROM Skirmish_Event
    GROUP BY battle_day
)
SELECT
    battle_day,
    total_damage,
    strike_count,
    ROUND(
        AVG(total_damage) OVER (
            ORDER BY battle_day
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 0
    )                                                       AS rolling_3day_avg_damage,
    ROUND(
        AVG(strike_count) OVER (
            ORDER BY battle_day
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 0
    )                                                       AS rolling_3day_avg_strikes
FROM daily_damage
ORDER BY battle_day;


-- ============================================================================
-- QUERY D: RANK() within Classification — Intra-Tier Performance
-- ----------------------------------------------------------------------------
-- Ranks warriors within their own classification tier (Maharathi / Atirathi /
-- Rathi) by kill count. Mirrors Uber's "top earners within city-region" logic.
-- ============================================================================

WITH class_kills AS (
    SELECT
        w.name                                  AS warrior,
        w.classification,
        COUNT(*)                                AS total_strikes,
        SUM(CASE WHEN se.outcome = 'kill'
                 THEN 1 ELSE 0 END)            AS kills,
        ROUND(100.0 *
            SUM(CASE WHEN se.outcome = 'kill' THEN 1 ELSE 0 END)
            / COUNT(*), 2)                     AS kill_rate_pct
    FROM Skirmish_Event se
    JOIN Warrior w ON se.attacker_id = w.id
    GROUP BY w.id, w.name, w.classification
)
SELECT
    classification,
    warrior,
    total_strikes,
    kills,
    kill_rate_pct,
    RANK() OVER (
        PARTITION BY classification
        ORDER BY kills DESC
    )                                           AS rank_within_class,
    ROUND(
        AVG(kill_rate_pct) OVER (
            PARTITION BY classification
        ), 2
    )                                           AS avg_kill_rate_for_class
FROM class_kills
ORDER BY classification, rank_within_class;


-- ============================================================================
-- QUERY E: Outcome Funnel by Classification (Conversion Rate Analysis)
-- ----------------------------------------------------------------------------
-- Computes a strike-outcome funnel per classification — analogous to
-- Uber's conversion funnel from request → trip → completion.
-- ============================================================================

SELECT
    w.classification,
    COUNT(*)                                                AS total_strikes,
    SUM(CASE WHEN se.outcome = 'hit'     THEN 1 ELSE 0 END) AS hits,
    SUM(CASE WHEN se.outcome = 'kill'    THEN 1 ELSE 0 END) AS kills,
    SUM(CASE WHEN se.outcome = 'miss'    THEN 1 ELSE 0 END) AS misses,
    SUM(CASE WHEN se.outcome = 'retreat' THEN 1 ELSE 0 END) AS retreats,
    ROUND(100.0 * SUM(CASE WHEN se.outcome IN ('hit','kill') THEN 1 ELSE 0 END)
          / COUNT(*), 1)                                    AS contact_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN se.outcome = 'kill' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN se.outcome IN ('hit','kill') THEN 1 ELSE 0 END), 0), 1)
                                                            AS kill_conversion_pct
FROM Skirmish_Event se
JOIN Warrior w ON se.attacker_id = w.id
GROUP BY w.classification
ORDER BY contact_rate_pct DESC;


-- ============================================================================
-- QUERY F: Faction-level Battle Performance (Existing Schema + Event Log)
-- ----------------------------------------------------------------------------
-- Joins the Skirmish_Event log with the original Faction / Kingdom / Warrior
-- hierarchy — linking the event-level data back to the entity model.
-- ============================================================================

SELECT
    f.name                                  AS faction,
    COUNT(DISTINCT se.attacker_id)          AS active_warriors,
    COUNT(*)                                AS total_strikes,
    SUM(se.damage_dealt)                    AS total_damage_dealt,
    ROUND(AVG(se.damage_dealt), 1)          AS avg_damage_per_strike,
    SUM(CASE WHEN se.outcome='kill'
             THEN 1 ELSE 0 END)            AS total_kills,
    ROUND(100.0 *
        SUM(CASE WHEN se.outcome='kill' THEN 1 ELSE 0 END)
        / COUNT(*), 1)                      AS kill_rate_pct,
    DENSE_RANK() OVER (
        ORDER BY SUM(se.damage_dealt) DESC
    )                                       AS faction_damage_rank
FROM Skirmish_Event se
JOIN Warrior  w ON se.attacker_id = w.id
JOIN Kingdom  k ON w.kingdom_id   = k.id
JOIN Faction  f ON k.faction_id   = f.id
GROUP BY f.id, f.name
ORDER BY total_damage_dealt DESC;

-- ============================================================================
-- End of analytics.sql
-- ============================================================================
