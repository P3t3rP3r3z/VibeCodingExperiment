import os.path
import base64
import re
from bs4 import BeautifulSoup
import database

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def get_gmail_service():
    """Authenticates with the Gmail API and returns a service object."""
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    try:
        service = build("gmail", "v1", credentials=creds)
        return service
    except HttpError as error:
        print(f"An error occurred: {error}")
        return None

def search_emails(service, query):
    """Searches for emails matching the given query."""
    try:
        response = service.users().messages().list(userId="me", q=query).execute()
        messages = []
        if "messages" in response:
            messages.extend(response["messages"])
        while "nextPageToken" in response:
            page_token = response["nextPageToken"]
            response = service.users().messages().list(userId="me", q=query, pageToken=page_token).execute()
            if "messages" in response:
                messages.extend(response["messages"])
        return messages
    except HttpError as error:
        print(f"An error occurred during email search: {error}")
        return []

def get_email_details(service, message_id):
    """Gets the full details of a single email."""
    try:
        message = service.users().messages().get(userId="me", id=message_id, format="full").execute()
        return message
    except HttpError as error:
        print(f"An error occurred while fetching email details: {error}")
        return None

def parse_email_body(parts):
    """Parses the body of an email, handling multipart messages."""
    if not parts:
        return ""

    body_text = ""
    for part in parts:
        mime_type = part.get("mimeType", "")
        body = part.get("body")
        data = body.get("data")
        if data:
            text = base64.urlsafe_b64decode(data).decode("utf-8")
            if "text/plain" in mime_type:
                body_text += text
            elif "text/html" in mime_type:
                soup = BeautifulSoup(text, "html.parser")
                body_text += soup.get_text()
        elif "parts" in part:
            # Recursive call for nested parts
            body_text += parse_email_body(part["parts"])

    return body_text

def extract_invoice_info(text):
    """Extracts invoice information from email text."""
    # Very generic patterns, to be refined later
    amount_due = re.search(r"(?:Amount Due|Total|Amount)[\s:]*\$([0-9,]+\.\d{2})", text, re.IGNORECASE)
    due_date = re.search(r"(?:Due Date|Payment Due on)[\s:]*([A-Za-z]{3,9}\s\d{1,2},\s\d{4}|\d{1,2}/\d{1,2}/\d{4})", text, re.IGNORECASE)

    info = {}
    if amount_due:
        info["amount_due"] = amount_due.group(1)
    if due_date:
        info["due_date"] = due_date.group(1)
    return info if info else None

def extract_shipping_info(text):
    """Extracts shipping information from email text."""
    # Regex for common tracking numbers (UPS, USPS, FedEx)
    tracking_regex = r"\b(1Z[0-9A-Z]{16}|9[1-5]\d{20}|92\d{24}|\d{12}|\d{15})\b"
    tracking_number = re.search(tracking_regex, text)

    info = {}
    if tracking_number:
        info["tracking_number"] = tracking_number.group(0)
    return info if info else None

def process_emails():
    """Main function to orchestrate email fetching and parsing."""
    service = get_gmail_service()
    if not service:
        return

    conn = database.create_connection()
    if not conn:
        print("Failed to connect to the database. Aborting.")
        return

    # Search for emails with common keywords
    # We can combine queries with OR, e.g., "subject:invoice OR subject:shipped"
    queries = {
        "invoice": "subject:invoice OR subject:\"payment due\"",
        "shipping": "subject:shipped OR subject:\"tracking number\""
    }

    all_extracted_data = []

    for category, query in queries.items():
        print(f"--- Searching for {category} emails ---")
        messages = search_emails(service, query)
        if not messages:
            print(f"No emails found for query: {query}")
            continue

        for message_summary in messages[:5]: # Limit to 5 for testing
            msg_id = message_summary["id"]
            message = get_email_details(service, msg_id)
            if not message:
                continue

            payload = message.get("payload", {})
            headers = payload.get("headers", [])
            parts = payload.get("parts", [])

            subject = next((h["value"] for h in headers if h["name"].lower() == "subject"), "No Subject")
            from_sender = next((h["value"] for h in headers if h["name"].lower() == "from"), "No Sender")

            # The body can be in the main payload or in parts
            if parts:
                body_text = parse_email_body(parts)
            else:
                body_data = payload.get("body", {}).get("data")
                if body_data:
                    body_text = base64.urlsafe_b64decode(body_data).decode("utf-8")
                else:
                    body_text = ""

            print(f"\nProcessing email from: {from_sender} with subject: {subject}")

            data = {"from": from_sender, "subject": subject, "type": category}
            if category == "invoice":
                invoice_data = extract_invoice_info(body_text)
                if invoice_data:
                    print(f"  Found invoice data: {invoice_data}")
                    data.update(invoice_data)
            elif category == "shipping":
                shipping_data = extract_shipping_info(body_text)
                if shipping_data:
                    print(f"  Found shipping data: {shipping_data}")
                    data.update(shipping_data)

            # If we extracted new data, save it to the database
            if len(data) > 3: # i.e., more than just from, subject, type
                database.add_record(conn, data)
                print(f"  Saved record to database.")

            all_extracted_data.append(data)

    conn.close()
    return all_extracted_data


if __name__ == "__main__":
    # This main block is for testing. It will attempt to authenticate,
    # then fetch and parse emails, and save them to the database.
    # The user needs to have their `credentials.json` file in place.
    print("Initializing database...")
    database.initialize_database()

    print("\nStarting email processing...")
    extracted_data = process_emails()
    if extracted_data:
        print("\n--- Summary of Processed Emails ---")
        # Now we would query the database to show the result,
        # but for this test script, we'll just print the count.
        print(f"Processed {len(extracted_data)} emails.")
    else:
        print("\nNo data was extracted.")
