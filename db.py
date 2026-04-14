import mysql.connector

def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="flaskuser",
        password="Flask@1234",
        database="medicine_finder"
    )
    return connection
