import sqlite3
from sqlite3 import Error
import datetime

DATABASE_NAME = "orders.db"

def create_connection():
    """Create a database connection to the SQLite database."""
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        return conn
    except Error as e:
        print(e)
    return conn

def create_table(conn):
    """Create the orders table if it doesn't exist."""
    try:
        sql_create_orders_table = """ CREATE TABLE IF NOT EXISTS orders (
                                        id integer PRIMARY KEY,
                                        email_from text NOT NULL,
                                        email_subject text NOT NULL,
                                        type text NOT NULL,
                                        amount_due text,
                                        due_date text,
                                        tracking_number text,
                                        timestamp datetime NOT NULL
                                    ); """
        c = conn.cursor()
        c.execute(sql_create_orders_table)
    except Error as e:
        print(e)

def add_record(conn, data):
    """
    Add a new record to the orders table.
    'data' is a dictionary containing the extracted info.
    """
    sql = ''' INSERT INTO orders(email_from, email_subject, type, amount_due, due_date, tracking_number, timestamp)
              VALUES(?,?,?,?,?,?,?) '''
    cur = conn.cursor()

    record = (
        data.get("from", "N/A"),
        data.get("subject", "N/A"),
        data.get("type", "N/A"),
        data.get("amount_due"),
        data.get("due_date"),
        data.get("tracking_number"),
        datetime.datetime.now()
    )

    cur.execute(sql, record)
    conn.commit()
    return cur.lastrowid

def get_all_records(conn):
    """Query all rows in the orders table."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders ORDER BY timestamp DESC")

    rows = cur.fetchall()
    return rows

def initialize_database():
    """Initializes the database and creates the table."""
    conn = create_connection()
    if conn is not None:
        create_table(conn)
        conn.close()
        print("Database initialized successfully.")
    else:
        print("Error! cannot create the database connection.")

if __name__ == '__main__':
    # This will initialize the database when the script is run directly.
    initialize_database()
