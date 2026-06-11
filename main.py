import sqlite3
import random
import time
import re
from datetime import datetime
conn = sqlite3.connect("quiz.db")
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    score INTEGER DEFAULT 0
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS quizzes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_name TEXT NOT NULL,
    total_questions INTEGER NOT NULL,
    time_limit INTEGER NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS questions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    quiz_id INTEGER,
    question TEXT NOT NULL,
    option1 TEXT NOT NULL,
    option2 TEXT NOT NULL,
    option3 TEXT NOT NULL,
    option4 TEXT NOT NULL,
    answer TEXT NOT NULL,
    FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
    ON DELETE CASCADE
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_attempts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    name TEXT,
    quiz_id INTEGER,
    score INTEGER,
    attempt_date TEXT,
    FOREIGN KEY(email) REFERENCES users(email),
    FOREIGN KEY(quiz_id) REFERENCES quizzes(id)
)
""")

conn.commit()
def create_quiz():
    print("\nCREATE QUIZ")
    try:
        quiz_name = input("Quiz Name: ")
        total_questions = int(input("Number Of Questions: "))                   
        time_limit = int(input("Time Limit (Minutes): "))                    
        cursor.execute("""
        INSERT INTO quizzes
        (
            quiz_name,
            total_questions,
            time_limit
        )
        VALUES(?,?,?)
        """,
        (
            quiz_name,
            total_questions,
            time_limit
        ))
        conn.commit()
        print("Quiz Created Successfully")
    except ValueError:
        print("Please Enter Valid Numbers")
def add_question():
    cursor.execute("SELECT * FROM quizzes")
    quizzes = cursor.fetchall()
    if len(quizzes) == 0:
        print("No Quiz Found")
        return
    print("\nAVAILABLE QUIZZES\n")
    for q in quizzes:
        print(
            "ID:", q[0],
            "| Name:", q[1]
        )
    try:
        quiz_id = int(input("\nQuiz ID: "))                    
    except ValueError:
        print("Invalid Quiz ID")
        return
    question = input("Question: ")
    option1 = input("Option 1: ")    
    option2 = input("Option 2: ")            
    option3 = input("Option 3: ")    
    option4 = input("Option 4: ")
    answer = input("Correct Answer: ")
    if answer not in [
        option1,
        option2,
        option3,
        option4
    ]:
        print("Correct Answer Must Match One Option")                    
        return
    cursor.execute("""
    INSERT INTO questions
    (
        quiz_id,
        question,
        option1,
        option2,
        option3,
        option4,
        answer
    )
    VALUES(?,?,?,?,?,?,?)
    """,
    (
        quiz_id,
        question,
        option1,
        option2,
        option3,
        option4,
        answer
    ))
    conn.commit()
    print("Question Added Successfully")
def start_quiz():
    print("\nSTART QUIZ")
    username = input("Enter Name: ")
    email = input("Enter Email: ")
    if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$",email):    
        print("Invalid Email")
        return
    cursor.execute("""
    SELECT *
    FROM users
    WHERE email = ?
    """,
    (email,)
    )
    existing_user = cursor.fetchone()
    if existing_user is None:
        cursor.execute("""
        INSERT INTO users
        (
            email,
            name,
            score
        )
        VALUES(?,?,?)
        """,
        (
            email,
            username,
            0
        ))
        conn.commit()
    cursor.execute(
        "SELECT * FROM quizzes"
    )
    quizzes = cursor.fetchall()
    if len(quizzes) == 0:
        print("No Quiz Available")
        return
    print("\nAVAILABLE QUIZZES\n")
    for q in quizzes:
        print(
            "ID:", q[0],
            "| Name:", q[1],
            "| Questions:", q[2],
            "| Time:", q[3], "Minutes"
        )
    try:
        quiz_id = int(input("\nChoose Quiz ID: "))
    except ValueError:
        print("Invalid Quiz ID")
        return
    cursor.execute("""
    SELECT total_questions,
           time_limit
    FROM quizzes
    WHERE id = ?
    """,
    (quiz_id,)
    )
    quiz = cursor.fetchone()
    if quiz is None:
        print("Invalid Quiz")
        return
    total_questions = quiz[0]
    time_limit = quiz[1]
    cursor.execute("""
    SELECT *
    FROM questions
    WHERE quiz_id = ?
    """,
    (quiz_id,)
    )
    questions = cursor.fetchall()
    if len(questions) < total_questions:
        print("Not Enough Questions Added To This Quiz")                    
        return
    random.shuffle(questions)           
    questions = questions[:total_questions]
    total_time = time_limit * 60
    start_time = time.time()
    score = 0
    for q in questions:
        elapsed_time = (time.time() - start_time)
        remaining_time = (total_time - elapsed_time)
        if remaining_time <= 0:
            print("\nTIME IS UP")
            break
        minutes = int(remaining_time // 60)
        seconds = int(remaining_time%60)
        print("Time Left:",minutes,"m",seconds,"s")
        print("\nQuestion:")
        print(q[2])
        options = [q[3],q[4],q[5],q[6]]
        random.shuffle(options)
        print("1.", options[0])
        print("2.", options[1])
        print("3.", options[2])
        print("4.", options[3])
        answer = input("Choose Option: ")
        if answer == "1":
            selected = options[0]
        elif answer == "2":
            selected = options[1]
        elif answer == "3":
            selected = options[2]
        elif answer == "4":
            selected = options[3]
        else:
            print("Invalid Option")
            continue
        if selected.lower() == q[7].lower():
            print("Correct")
            score += 1
        else:
            print("Wrong")
            print("Correct Answer is:",q[7])
    print("\nQUIZ FINISHED")
    print("Final Score:",score,"/", total_questions)
    percentage = (score / total_questions)*100
    print("Percentage:",round(percentage, 2),"%")
    cursor.execute("""
    UPDATE users
    SET score =
    CASE
        WHEN ? > score THEN ?
        ELSE score
    END
    WHERE email = ?
    """,
    (
        score,
        score,
        email
    ))
    attempt_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""INSERT INTO quiz_attempts
    (
        email,
        name,
        quiz_id,
        score,
        attempt_date
    )
    VALUES(?,?,?,?,?)
    """,
    (
        email,
        username,
        quiz_id,
        score,
        attempt_date
    ))

    conn.commit()
def leaderboard():
    print("\nLEADERBOARD\n")
    cursor.execute("""SELECT name, score  FROM users ORDER BY score DESC LIMIT 10""")
    data = cursor.fetchall()
    if len(data) == 0:
        print("No Records Found")
        return
    rank = 1
    for user in data:
        print(rank,".",user[0],"-",user[1])
        rank += 1
def reports():
    print("\nREPORTS\n")
    cursor.execute("SELECT COUNT(*) FROM users")
    print("Total Users:",cursor.fetchone()[0])
    cursor.execute("SELECT COUNT(*) FROM quizzes")
    print("Total Quizzes:",cursor.fetchone()[0])
    cursor.execute("SELECT COUNT(*) FROM questions")        
    print("Total Questions:",cursor.fetchone()[0])
    cursor.execute("SELECT MAX(score) FROM quiz_attempts")
    result = cursor.fetchone()[0]
    if result is None:
        result = 0
    print("Highest Score:",result)

while True:
    print("""
ONLINE QUIZ SYSTEM


1. Create Quiz
2. Add Question
3. Start Quiz
4. Leaderboard
5. Reports
6. Exit
""")
    choice = input("Enter Choice: ")
    if choice == "1":
        create_quiz()
    elif choice == "2":
        add_question()
    elif choice == "3":
        start_quiz()
    elif choice == "4":
        leaderboard()
    elif choice == "5":
        reports()
    elif choice == "6":
        print("Thank You")
        break
    else:
        print("Invalid Choice")
conn.close()