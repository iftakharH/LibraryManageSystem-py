import csv
import os
from datetime import datetime, timedelta

# ------------------- BOOK CATALOGUE FUNCTIONS -------------------

def load_catalogue(csv_filename):
    catalogue = []
    if not os.path.exists(csv_filename):
        return catalogue
    with open(csv_filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            catalogue.append({
                "Title": row["Title"],
                "Author": row["Author"],
                "Year": int(row["Year"]),
                "ISBN": row["ISBN"],
                "Copies": int(row["Copies"])
            })
        print("books are loaded successfully.")
    return catalogue


def save_catalogue(csv_filename, catalogue):
    with open(csv_filename, mode="w", newline="", encoding="utf-8") as file:
        fieldnames = ["Title", "Author", "Year", "ISBN", "Copies"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for book in catalogue:
            writer.writerow(book)
    print(f"Catalogue saved to '{csv_filename}' successfully.")


def add_book(catalogue, title, author, year, isbn, copies):
    catalogue.append({
        "Title": title,
        "Author": author,
        "Year": int(year),
        "ISBN": isbn,
        "Copies": int(copies)
    })
    print("Book added successfully.")


def display_books(books_list):
    if not books_list:
        print("No books found.")
        return
    print(f"{'Title':30} {'Author':20} {'Year':6} {'ISBN':20} {'Copies':6}")
    for book in books_list:
        print(f"{book['Title'][:30]:30} {book['Author'][:20]:20} {book['Year']:6} {book['ISBN']:20} {book['Copies']:6}")


def search_by_title(catalogue, keyword):
    return [book for book in catalogue if keyword.lower() in book["Title"].lower()]


def search_by_author(catalogue, author):
    return [book for book in catalogue if author.lower() in book["Author"].lower()]


def sort_by_title(catalogue):
    catalogue.sort(key=lambda x: x["Title"])
    print("Books sorted by title successfully.")


def sort_by_year(catalogue):
    # Ensure year is treated as integer for proper numerical sorting
    catalogue.sort(key=lambda x: int(x["Year"]))
    print("Books sorted by year successfully.")



# ------------------- USER MANAGEMENT FUNCTIONS -------------------

def load_users(csv_filename):
    """
    Load user data from a CSV file.
    Returns a list of user dictionaries.
    Handles BooksBorrowed stored as: "Title|YYYY-MM-DD;Title2|YYYY-MM-DD"
    """
    users = []
    if not os.path.exists(csv_filename):
        print(f"File '{csv_filename}' not found. Starting with empty users list.")
        return users
    try:
        with open(csv_filename, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Parse borrowed books string into list of dicts
                borrowed_books = []
                raw_borrowed = row["BooksBorrowed"]
                if raw_borrowed.strip():
                    entries = raw_borrowed.split(";")
                    for entry in entries:
                        if "|" in entry:
                            title, due = entry.split("|")
                            borrowed_books.append({"Title": title, "DueDate": due})
                users.append({
                    "ID": row["ID"],
                    "Name": row["Name"],
                    "Email": row["Email"],
                    "Address": row["Address"],
                    "Fine": float(row["Fine"]),
                    "BooksBorrowed": borrowed_books
                })
        print("Users loaded successfully.")
    except Exception as e:
        print(f"Error loading users: {e}")
    return users


def save_users(csv_filename, users):
    """
    Save user data into a CSV file.
    Borrowed books are stored as: "Title|YYYY-MM-DD;Title2|YYYY-MM-DD"
    """
    try:
        with open(csv_filename, mode="w", newline="", encoding="utf-8") as file:
            fieldnames = ["ID", "Name", "Email", "Address", "Fine", "BooksBorrowed"]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for user in users:
                borrowed_str = ";".join([f"{b['Title']}|{b['DueDate']}" for b in user["BooksBorrowed"]])
                writer.writerow({
                    "ID": user["ID"],
                    "Name": user["Name"],
                    "Email": user["Email"],
                    "Address": user["Address"],
                    "Fine": user["Fine"],
                    "BooksBorrowed": borrowed_str
                })
        print(f"Users saved to '{csv_filename}' successfully.")
        return True
    except Exception as e:
        print(f"Error saving users: {e}")
        return False


def register_user(users, Name, Email, Address):
    user_id = f"LIB{len(users)+1:04d}"
    new_user = {
        "ID": user_id,
        "Name": Name,
        "Email": Email,
        "Address": Address,
        "BooksBorrowed": [],
        "Fine": 0.0
    }
    users.append(new_user)
    print(f"User registered successfully with ID: {user_id}")
    return user_id


def display_user_details(users, user_id):
    for user in users:
        if user["ID"] == user_id:
            print(f"ID: {user['ID']}")
            print(f"Name: {user['Name']}")
            print(f"Email: {user['Email']}")
            print(f"Address: {user['Address']}")
            print(f"Fine: ${user['Fine']:.2f}")
            print(f"Books Borrowed: {len(user['BooksBorrowed'])}")
            return
    print("User not found.")


def pay_fine(users, user_id):
    for user in users:
        if user["ID"] == user_id:
            user["Fine"] = 0.0
            print("Fine paid successfully.")
            return
    print("User not found.")


# ------------------- BORROWING & RETURNING FUNCTIONS -------------------

def borrow_book(users, catalogue, user_id, book_title):
    for user in users:
        if user["ID"] == user_id:
            if user["Fine"] > 0:
                print("Please pay outstanding fines before borrowing.")
                return
            for book in catalogue:
                if book["Title"].lower() == book_title.lower():
                    if book["Copies"] > 0:
                        due_date = datetime.now() + timedelta(weeks=2)
                        user["BooksBorrowed"].append({"Title": book["Title"], "DueDate": due_date.strftime("%Y-%m-%d")})
                        book["Copies"] -= 1
                        print(f"Book borrowed successfully! Due on {due_date.date()}")
                        return
                    else:
                        print("No copies available.")
                        return
            print("Book not found.")
            return
    print("User not found.")


def return_book(users, catalogue, user_id, book_title, return_date):
    return_date_obj = datetime.strptime(return_date, "%Y-%m-%d")
    for user in users:
        if user["ID"] == user_id:
            for borrowed in user["BooksBorrowed"]:
                if borrowed["Title"].lower() == book_title.lower():
                    due_date = datetime.strptime(borrowed["DueDate"], "%Y-%m-%d")
                    if return_date_obj > due_date:
                        late_days = (return_date_obj - due_date).days
                        fine = late_days * 2
                        user["Fine"] += fine
                        print(f"Book returned late. Fine incurred: ${fine:.2f}")
                    else:
                        print("Book returned on time. No fines.")
                    user["BooksBorrowed"].remove(borrowed)
                    for book in catalogue:
                        if book["Title"].lower() == book_title.lower():
                            book["Copies"] += 1
                    return
            print("Book not found in user's borrowed list.")
            return
    print("User not found.")
