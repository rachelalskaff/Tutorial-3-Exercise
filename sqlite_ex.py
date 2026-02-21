import sqlite3

# connecting to sqlite
conn = sqlite3.connect("students.db")
# foreign keys are off in sqlite by default
conn.execute("PRAGMA foreign_keys = ON;") 
cursor = conn.cursor()

# given helper function to inspect table contents
def print_table(cursor, table_name):
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    print(f"\nTable: {table_name}")
    print(" | ".join(columns))
    print("-" * 30)
    for row in rows:
        print(" | ".join(str(value) for value in row))

# creating the tables
cursor.execute("""
CREATE TABLE student (
    student_id INTEGER PRIMARY KEY,   
    name TEXT NOT NULL,
    age INT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE registered_courses (
    student_id INT,
    course_id INT,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id)
)
""")

cursor.execute("""
CREATE TABLE grades (
    student_id INT,
    course_id INT,
    grade REAL,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id, course_id)
        REFERENCES registered_courses(student_id, course_id)
)
""")

# sample students
students = [
    (1, 'Alice', 21),
    (2, 'Bob', 19),
    (3, 'Charlie', 18)
]
cursor.executemany("INSERT INTO student (student_id, name, age) VALUES (?, ?, ?)", students)

# sample courses (i chose 2 per student)
registered = [
    (1, 101), (1, 102),
    (2, 101), (2, 103),
    (3, 102), (3, 103)
]
cursor.executemany("INSERT INTO registered_courses (student_id, course_id) VALUES (?, ?)", registered)

# sample grades (1 grade per course)
grades = [
    (1, 101, 93),
    (1, 102, 96),
    (2, 101, 72),
    (2, 103, 90),
    (3, 102, 84),
    (3, 103, 65)
]
cursor.executemany("INSERT INTO grades (student_id, course_id, grade) VALUES (?, ?, ?)", grades)

conn.commit()

# printing tables function 
def print_table(table_name):
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    cols = [desc[0] for desc in cursor.description]
    print(f"\nTable: {table_name}")
    print(" | ".join(cols))
    print("-" * 40)
    for row in rows:
        print(row)

print_table("student")
print_table("registered_courses")
print_table("grades")

# query(1) maximun grade for a student 
student_id = 1

cursor.execute("""
SELECT g.student_id, g.course_id, g.grade AS max_grade
FROM grades g
WHERE g.student_id = ?
  AND g.grade = (
      SELECT MAX(grade)
      FROM grades
      WHERE student_id = ?
  )
""", (student_id, student_id))

print(f"\nMaximum grade for student_id = {student_id}:")
for row in cursor.fetchall():
    print(row)

# query(2) average grade of each student 
cursor.execute("""
SELECT student_id, AVG(grade) AS avg_grade
FROM grades
GROUP BY student_id
ORDER BY student_id
""")

print("\nAverage grade for each student:")
for row in cursor.fetchall():
    print(row)

conn.close()