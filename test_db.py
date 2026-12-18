
from database.db import get_db_connection

connection = get_db_connection()

if connection:
    print("MySQL Database Connected Successfully!")
    print("Database:", connection.database)
    connection.close()
else:
    print("Database Connection Failed!")
