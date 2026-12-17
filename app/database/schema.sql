CREATE TABLE IF NOT EXISTS reviews(
 id INTEGER PRIMARY KEY AUTOINCREMENT, review TEXT NOT NULL,
 sentiment TEXT NOT NULL, confidence REAL, score REAL NOT NULL,
 themes TEXT NOT NULL, explanation TEXT, suggestion TEXT, engine TEXT,
 created_at TEXT DEFAULT (datetime('now','localtime')));
