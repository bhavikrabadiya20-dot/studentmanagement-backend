import os
from pathlib import Path
from dotenv import load_dotenv
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import psycopg2
from pydantic import BaseModel

load_dotenv()
app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows specific origins defined in the list above
    allow_credentials=False,  # Allows cookies, authorization headers, or TLS client certificates
    allow_methods=["*"],  # Allows all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allows all headers (Authorization, Content-Type, etc.)
)
#connection = psycopg2.connect(
    #host = 'localhost',
    #port = '5432',
   # database = 'postgres',
  #  user = 'postgres',
 #   password = 'bhavik'
#)

def get_connection():
    global connection
    if connection is None or connection.closed != 0:
        connection = psycopg2.connect(os.getenv("DATABASE_URL"))
        connection.autocommit = True
    return connection

connection = psycopg2.connect(os.getenv("DATABASE_URL"))
connection.autocommit = True

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None

#get all students
@app.get('/student')
def get_all_student():
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute('SELECT * FROM student')
            rows = cursor.fetchall()
    except psycopg2.OperationalError:
        global connection
        connection = psycopg2.connect(os.getenv("DATABASE_URL"))
        connection.autocommit = True
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM student')
            rows = cursor.fetchall()
    print(rows) #[(102, 'Elon', 'React'), (101, 'Steav Jobs', 'AI')] => this is we have 
    result = []
    for row in rows:    #row is a tuple (102, 'Elon', 'React') rows is a list of tuples [(102, 'Elon', 'React'), (101, 'Steav Jobs', 'AI')]
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    return result

    # [{'id': 102, 'name': 'Elon', 'course': 'React'}, {'id': 101, 'name': 'Steav Jobs', 'course': 'AI'}] => this is what we want to return
@app.get('/student/{id}')
def get_student(id: int):
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT * FROM student WHERE id = %s', (id,))
            row = cursor.fetchone()

        if row is None:
            raise HTTPException(status_code=404, detail='Student not found')
        
        return {
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except:
        raise HTTPException(status_code=404,detail='ID Not Found')

#create Student Record

@app.post('/student')
def create_student_record(student: Student ):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO student VALUES (%s,%s,%s)',(student.id,student.name,student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail='Student Record Successfully Inserted') #if we get any error into the return then use this raise instead of the return
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        return HTTPException(status_code=400,detail='ID Already Exist') 

#Update Student Record
@app.put('/student/{id}')
def update_student_record(id : int, student : Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE student SET id=%s,name=%s,course=%s WHERE id=%s',(student.id,student.name,student.course,id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404,detail='Invalid ID')
        connection.commit()
        cursor.close()
        return HTTPException(status_code=200,detail='Record Updated Successfully')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400,detail='New ID is Already exist')


@app.patch('/student/{id}')
def partial_update(id : int,student : Student):
    cursor= connection.cursor()
    if(student.id!=None):
        cursor.execute('UPDATE student SET id=%s WHERE id=%s',(student.id,id))
  
    if(student.name!=None):
        cursor.execute('UPDATE student SET name=%s WHERE id=%s',(student.name,id))
    
    if(student.course!=None):
        cursor.execute('UPDATE student SET course=%s WHERE id=%s',(student.course,id))
    if(cursor.rowcount== 0):
        cursor.close()
        raise HTTPException(status_code=404,detail='Invalide Id')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200,detail='Record partially')


@app.delete('/student/{id}')
def delete_student(id: int):
    try:
        with connection.cursor() as cursor:
            cursor.execute('DELETE FROM student WHERE id = %s', (id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail='Invalid ID')
        connection.commit()
        raise HTTPException (status_code=200,detail= 'Record Deleted Successfully')
    except psycopg2.Error as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    