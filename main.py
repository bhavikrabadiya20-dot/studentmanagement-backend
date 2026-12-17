from fastapi import FastAPI
import psycopg2

app = FastAPI()

@app.get('/user')
def get_user():
    print("HI")
    return 'welcome'

@app.get('/student')
def get_all_student():
    with connection.cursor() as cursor:
        cursor.execute('SELECT * FROM student')
        rows = cursor.fetchall()

    result = []
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    return result


connection = psycopg2.connect(
    host = '127.0.0.1',
    port = "5432",
    database = 'postgres',
    user = 'postgres',
    password = 'bhavik'
)
connection.autocommit = True