# Order Management Web App

This application helps you manage your orders, invoices, and shipments by automatically parsing your Gmail emails and displaying the key information on a simple web page.

## Features

-   **Automated Email Parsing:** Connects securely to your Gmail account to read and parse emails.
-   **Information Extraction:** Identifies and extracts common details like invoice amounts, due dates, and shipping tracking numbers.
-   **Local Data Storage:** Stores all extracted information locally in a lightweight SQLite database (`orders.db`).
-   **Web Dashboard:** Displays all your data in a clean, easy-to-read table, accessible from any device on your local network.
-   **Raspberry Pi Ready:** Designed to be lightweight and run 24/7 on a device like a Raspberry Pi.

---

## Setup and Installation

Follow these steps to get the application running on your machine (e.g., a Raspberry Pi).

### 1. Prerequisites

-   **Python 3:** Make sure you have Python 3 installed. You can check by running `python3 --version`.
-   **pip:** The Python package installer. It usually comes with Python.

### 2. Get the Code

Download all the files from this project and place them together in a single directory on your machine. The directory should contain:
- `app.py`
- `email_processor.py`
- `database.py`
- `requirements.txt`
- `README.md`
- `templates/` (directory)
- `static/` (directory)

### 3. Install Dependencies

Navigate to the project directory in your terminal and run the following command to install the necessary Python libraries:

```bash
pip install -r requirements.txt
```

### 4. Generate Google API Credentials

This is the most important step. You need to give the application secure, read-only permission to access your Gmail account.

1.  **Go to the Google Cloud Console:** [https://console.cloud.google.com/](https://console.cloud.google.com/)
2.  **Create a New Project:** If you don't have one, create a new project.
3.  **Enable the Gmail API:** In the search bar, find and enable the "Gmail API".
4.  **Create Credentials:**
    *   Go to "APIs & Services" > "Credentials".
    *   Click "+ CREATE CREDENTIALS" and select "OAuth client ID".
    *   If prompted, configure the "OAuth consent screen". For "User Type", select "External" and fill in the required app name and email fields. You do not need to submit for verification for personal use.
    *   For "Application type", select **"Desktop app"**.
    *   Click "Create".
5.  **Download and Rename:**
    *   Click the "DOWNLOAD JSON" button.
    *   Rename the downloaded file to `credentials.json`.
    *   **Place this `credentials.json` file in the same directory as the Python scripts.**

---

## How to Run the Application

There are two main parts to the application, which you need to run separately.

### Step 1: Fetch and Process Emails

First, you need to run the email processor script. This will connect to your Gmail, search for relevant emails, extract the data, and save it to the database.

In your terminal, run:
```bash
python email_processor.py
```

**IMPORTANT:** The very first time you run this, a new tab or window will open in your web browser. You will need to log in to your Google account and grant the application permission. After you approve it, a `token.json` file will be created in your project directory. This saves your approval, so you won't have to log in every time.

You can run this script whenever you want to check for new emails (e.g., once a day).

### Step 2: Start the Web Server

To view your data, start the web server. This server runs continuously.

In your terminal, run:
```bash
python app.py
```

The server will start, and you will see a message like: `Open http://127.0.0.1:5000 in your browser.`

### Step 3: View Your Dashboard

Open your web browser and go to the address provided. If you are running this on a Raspberry Pi, you can access it from another computer on the same network by using the Raspberry Pi's IP address, for example: `http://192.168.1.10:5000`.

---

## How It Works

-   `email_processor.py`: The engine of the application. It handles connecting to Gmail, searching, parsing emails, and saving data to the database.
-   `database.py`: Manages all the database functions: creating the database file, defining the table structure, and adding/retrieving records.
-   `app.py`: A simple Flask web server that reads from the database and displays the data using the `index.html` template.
-   `templates/index.html`: The HTML page that creates the table you see in your browser.
-   `orders.db`: The SQLite database file where your data is stored. This file is created automatically.
-   `credentials.json`: Your private API credentials from Google (you must provide this).
-   `token.json`: Your authorization token, created automatically after you grant permission the first time.

## Future Improvements

-   **Add Outlook Support:** Extend the email processor to also connect to Outlook accounts.
-   **Refine Parsing:** Improve the regular expressions to handle a wider variety of email formats.
-   **Automated Execution:** Set up a cron job on the Raspberry Pi to run `email_processor.py` on a schedule (e.g., daily).
-   **Add a "Delete" button:** Add functionality to the web interface to remove entries.
