import sqlite3

connection = sqlite3.connect("student.db")
cursor = connection.cursor()

table_info = """
create table if not exists STUDENTS( 
    NAME VARCHAR(25),
    CLASS VARCHAR(25),
    SECTION VARCHAR(25),
    MARKS INTEGER
)"""

cursor.execute(table_info)

cursor.execute("insert into STUDENTS values('John', 'data science', 'A', 85)")
cursor.execute("insert into STUDENTS values('Jane', 'data science', 'B', 90)")
cursor.execute("insert into STUDENTS values('Doe', 'devops', 'C', 75)")
cursor.execute("insert into STUDENTS values('Alice', 'deep learning', 'A', 95)")
cursor.execute("insert into STUDENTS values('Bob', 'machine learning', 'B', 80)")
cursor.execute("insert into STUDENTS values('Charlie', 'machine learning', 'C', 70)")
cursor.execute("insert into STUDENTS values('Eve', 'web development', 'A', 88)")
cursor.execute("insert into STUDENTS values('Mallory', 'web development', 'B', 92)")
cursor.execute("insert into STUDENTS values('Oscar', 'ui/ux', 'C', 78)")

print("the inserted data is: ")
data = cursor.execute("""select * from STUDENTS""")

for row in data:
    print(row)

connection.commit()
connection.close()
