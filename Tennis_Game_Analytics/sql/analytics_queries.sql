-- Tennis Game Analytics: 20 analysis queries for the local SQLite database
-- Run these in DB Browser for SQLite, or copy one query into a SQL editor.

-- CATEGORIES AND COMPETITIONS (7)

-- 1. Number of competitions in each category
SELECT c.name AS category, COUNT(p.id) AS competition_count
FROM categories c LEFT JOIN competitions p ON p.category_id = c.id
GROUP BY c.id, c.name ORDER BY competition_count DESC;

-- 2. Competition counts by gender
SELECT COALESCE(gender, 'Not specified') AS gender, COUNT(*) AS competition_count
FROM competitions GROUP BY gender ORDER BY competition_count DESC;

-- 3. Competition counts by type
SELECT COALESCE(competition_type, 'Not specified') AS competition_type,
       COUNT(*) AS competition_count
FROM competitions GROUP BY competition_type ORDER BY competition_count DESC;

-- 4. Competition counts by level
SELECT COALESCE(level, 'Not specified') AS competition_level, COUNT(*) AS competition_count
FROM competitions GROUP BY level ORDER BY competition_count DESC;

-- 5. Categories that contain the most competitions
SELECT c.name AS category, COUNT(p.id) AS competition_count
FROM categories c JOIN competitions p ON p.category_id = c.id
GROUP BY c.id, c.name ORDER BY competition_count DESC LIMIT 10;

-- 6. Competition directory with category and competition details
SELECT p.name AS competition, c.name AS category, p.competition_type,
       p.gender, p.level, p.parent_id
FROM competitions p LEFT JOIN categories c ON c.id = p.category_id
ORDER BY c.name, p.name;

-- 7. Categories without any linked competitions
SELECT c.id, c.name, c.country_code
FROM categories c LEFT JOIN competitions p ON p.category_id = c.id
WHERE p.id IS NULL ORDER BY c.name;

-- COMPLEXES AND VENUES (7)

-- 8. Venue count for each tennis complex
SELECT x.name AS complex, COUNT(v.id) AS venue_count
FROM complexes x LEFT JOIN venues v ON v.complex_id = x.id
GROUP BY x.id, x.name ORDER BY venue_count DESC;

-- 9. Number of venues by country
SELECT COALESCE(country_name, 'Unknown') AS country, COUNT(*) AS venue_count
FROM venues GROUP BY country_name ORDER BY venue_count DESC;

-- 10. Number of venues by city
SELECT COALESCE(city_name, 'Unknown') AS city,
       COALESCE(country_name, 'Unknown') AS country, COUNT(*) AS venue_count
FROM venues GROUP BY city_name, country_name ORDER BY venue_count DESC;

-- 11. Venues with the largest listed capacity
SELECT name AS venue, city_name, country_name, capacity
FROM venues WHERE capacity IS NOT NULL ORDER BY capacity DESC LIMIT 20;

-- 12. Average and maximum listed venue capacity by country
SELECT country_name, ROUND(AVG(capacity), 0) AS average_capacity,
       MAX(capacity) AS largest_capacity, COUNT(capacity) AS venues_with_capacity
FROM venues GROUP BY country_name ORDER BY average_capacity DESC;

-- 13. Venue counts by time zone
SELECT COALESCE(timezone, 'Unknown') AS timezone, COUNT(*) AS venue_count
FROM venues GROUP BY timezone ORDER BY venue_count DESC;

-- 14. Complexes that do not have a linked venue
SELECT x.id, x.name
FROM complexes x LEFT JOIN venues v ON v.complex_id = x.id
WHERE v.id IS NULL ORDER BY x.name;

-- DOUBLES RANKINGS AND COMPETITORS (6)

-- 15. Latest available ranking period for each ranking and gender
WITH latest AS (
  SELECT ranking_name, gender, MAX(year * 100 + week) AS period_key
  FROM competitor_rankings GROUP BY ranking_name, gender
)
SELECT r.ranking_name, r.gender, r.year, r.week, COUNT(*) AS ranked_competitors
FROM competitor_rankings r JOIN latest l
  ON l.ranking_name = r.ranking_name AND l.gender = r.gender
 AND l.period_key = r.year * 100 + r.week
GROUP BY r.ranking_name, r.gender, r.year, r.week
ORDER BY r.ranking_name, r.gender;

-- 16. Top 10 ATP doubles competitors by rank
SELECT r.rank, c.name AS competitor, c.country, r.points, r.competitions_played
FROM competitor_rankings r JOIN competitors c ON c.id = r.competitor_id
WHERE r.ranking_name = 'ATP' ORDER BY r.rank, c.name LIMIT 10;

-- 17. Top 10 WTA doubles competitors by rank
SELECT r.rank, c.name AS competitor, c.country, r.points, r.competitions_played
FROM competitor_rankings r JOIN competitors c ON c.id = r.competitor_id
WHERE r.ranking_name = 'WTA' ORDER BY r.rank, c.name LIMIT 10;

-- 18. Number of ranked competitors by country and average rank
SELECT COALESCE(c.country, 'Unknown') AS country, COUNT(*) AS competitor_count,
       ROUND(AVG(r.rank), 1) AS average_rank
FROM competitor_rankings r JOIN competitors c ON c.id = r.competitor_id
GROUP BY c.country ORDER BY competitor_count DESC;

-- 19. Highest points total by ranking and gender
SELECT ranking_name, gender, MAX(points) AS highest_points
FROM competitor_rankings GROUP BY ranking_name, gender
ORDER BY ranking_name, gender;

-- 20. Competitors with the greatest reported ranking movement
SELECT r.ranking_name, r.gender, r.rank, c.name AS competitor, c.country,
       r.movement, r.points
FROM competitor_rankings r JOIN competitors c ON c.id = r.competitor_id
WHERE r.movement IS NOT NULL
ORDER BY ABS(r.movement) DESC, r.rank ASC LIMIT 20;
