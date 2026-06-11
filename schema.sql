CREATE TABLE users(
    email TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    score INTEGER DEFAULT 0
);

CREATE TABLE quizzes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_name TEXT NOT NULL,
    total_questions INTEGER NOT NULL,
    time_limit INTEGER NOT NULL
);

CREATE TABLE questions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER,
    question TEXT NOT NULL,
    option1 TEXT NOT NULL,
    option2 TEXT NOT NULL,
    option3 TEXT NOT NULL,
    option4 TEXT NOT NULL,
    answer TEXT NOT NULL,
    FOREIGN KEY(quiz_id) REFERENCES quizzes(id)
    ON DELETE CASCADE
);

CREATE TABLE quiz_attempts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    name TEXT,
    quiz_id INTEGER,
    score INTEGER,
    attempt_date TEXT,
    FOREIGN KEY(email) REFERENCES users(email),
    FOREIGN KEY(quiz_id) REFERENCES quizzes(id)
);