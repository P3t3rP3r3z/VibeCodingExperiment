from flask import Flask, render_template
import database

app = Flask(__name__)

@app.route('/')
def index():
    """Main page of the web application."""
    conn = database.create_connection()
    if conn is None:
        # Also, initialize the database if the file doesn't exist yet.
        database.initialize_database()
        conn = database.create_connection()
        if conn is None:
            return "Error: Could not connect to the database."

    # Ensure the table exists, just in case.
    database.create_table(conn)

    records = database.get_all_records(conn)
    conn.close()

    # These are the column names from the database schema.
    # We pass them to the template to render the table headers dynamically.
    columns = [
        "ID", "From", "Subject", "Type",
        "Amount Due", "Due Date", "Tracking Number", "Date Added"
    ]

    return render_template('index.html', records=records, columns=columns)

if __name__ == '__main__':
    print("Order Management Web App")
    print("-------------------------")
    print("NOTE: This only starts the web server to VIEW the data.")
    print("To fetch new emails, you must run: python email_processor.py")
    print("\nStarting web server...")
    print("Open http://127.0.0.1:5000 in your browser.")

    # Using host='0.0.0.0' makes it accessible from other devices on the network,
    # which is useful for a Raspberry Pi.
    app.run(debug=False, host='0.0.0.0', port=5000)
