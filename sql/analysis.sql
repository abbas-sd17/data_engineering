-- analysis.sql — example queries on curated `posts` (SQLite)
-- Run: sqlite3 data/processed/analytics.db < sql/analysis.sql
--
-- Dataset: JSONPlaceholder "posts" — id, userId, title, body, title_len (derived in pipeline)

-- Q1: How many posts per user? (top 10 by volume)
SELECT userId AS user_id, COUNT(*) AS post_count
FROM posts
GROUP BY userId
ORDER BY post_count DESC
LIMIT 10;

-- Q2: Longest titles (sample quality / outliers)
SELECT id, userId, title_len, title
FROM posts
ORDER BY title_len DESC
LIMIT 5;

-- Q3: Basic roll-up — average title length per user
SELECT userId AS user_id,
       ROUND(AVG(title_len), 2) AS avg_title_len,
       COUNT(*) AS n_posts
FROM posts
GROUP BY userId
ORDER BY avg_title_len DESC;
