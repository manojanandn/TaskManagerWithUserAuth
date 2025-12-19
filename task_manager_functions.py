"""
Task Manager with User Authentication - Functions Module

This module contains all the functions from the Jupyter notebook,
exported for testing purposes.
"""

import csv
import hashlib
import os

# ============================================================
# FEATURE 1: File Storage Infrastructure
# ============================================================

# Configuration - Data directory paths
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.csv")
TASKS_DIR = os.path.join(DATA_DIR, "tasks")

# Global variable to track logged-in user
current_user = None


# 1.1 Initialize data directory structure
def init_data_directory():
    """Create the data directory structure if it doesn't exist."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    if not os.path.exists(TASKS_DIR):
        os.makedirs(TASKS_DIR)
    # Create users file with header if it doesn't exist
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["username", "password_hash"])


# 1.2 Get file path for user credentials
def get_users_file_path():
    """Return the file path for storing user credentials."""
    return USERS_FILE


# 1.3 Generate user-specific task file path
def get_user_tasks_file_path(username):
    """Return the file path for a specific user's tasks."""
    return os.path.join(TASKS_DIR, f"{username}_tasks.csv")


# 1.4 Read data from CSV file
def read_csv_file(file_path):
    """Read data from a CSV file and return as a list of dictionaries."""
    if not os.path.exists(file_path):
        return []

    with open(file_path, "r", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


# 1.5 Write data to CSV file
def write_csv_file(file_path, data, fieldnames):
    """Write data to a CSV file from a list of dictionaries."""
    with open(file_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


# ============================================================
# FEATURE 2: User Registration System
# ============================================================


# 2.1 Hash password securely
def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


# 2.2 Load existing users from credentials file
def load_users():
    """Load all users from the credentials file."""
    return read_csv_file(USERS_FILE)


# 2.3 Check if username exists
def username_exists(username):
    """Check if a username already exists in the system."""
    users = load_users()
    for user in users:
        if user["username"] == username:
            return True
    return False


# 2.4 Save new user credentials
def save_user(username, password_hash):
    """Save a new user's credentials to the file."""
    users = load_users()
    users.append({"username": username, "password_hash": password_hash})
    write_csv_file(USERS_FILE, users, ["username", "password_hash"])


# 2.5 Register user (programmatic version for testing)
def register_user_programmatic(username, password):
    """
    Register a new user programmatically.
    Returns True if successful, False if username already exists.
    """
    if username_exists(username):
        return False

    password_hash = hash_password(password)
    save_user(username, password_hash)
    return True


# 2.5 Register user (interactive version)
def register_user():
    """Register a new user interactively."""
    print("\n=== User Registration ===")
    username = input("Enter username: ").strip()

    if not username:
        print("Error: Username cannot be empty.")
        return False

    if username_exists(username):
        print(
            f"Error: Username '{username}' already exists. Please choose a different username."
        )
        return False

    password = input("Enter password: ").strip()

    if not password:
        print("Error: Password cannot be empty.")
        return False

    password_hash = hash_password(password)
    save_user(username, password_hash)
    print(f"Success! User '{username}' has been registered.")
    return True


# ============================================================
# FEATURE 3: User Login System
# ============================================================


# 3.1 Verify password against stored hash
def verify_password(password, stored_hash):
    """Verify a password against a stored hash."""
    return hash_password(password) == stored_hash


# 3.2 Look up user by username
def get_user(username):
    """Look up a user by username and return their data, or None if not found."""
    users = load_users()
    for user in users:
        if user["username"] == username:
            return user
    return None


# 3.3 Login user (programmatic version for testing)
def login_user_programmatic(username, password):
    """
    Login a user programmatically.
    Returns username if successful, None if failed.
    """
    user = get_user(username)
    if user is None:
        return None

    if verify_password(password, user["password_hash"]):
        return username
    return None


# 3.3 Login user (interactive version)
def login_user():
    """Login a user interactively. Returns username on success, None on failure."""
    global current_user

    print("\n=== User Login ===")
    username = input("Enter username: ").strip()
    password = input("Enter password: ").strip()

    user = get_user(username)
    if user is None:
        print("Error: Username not found.")
        return None

    if verify_password(password, user["password_hash"]):
        current_user = username
        print(f"Welcome back, {username}!")
        return username
    else:
        print("Error: Incorrect password.")
        return None


# ============================================================
# FEATURE 4: Task Data Management (Core CRUD Utilities)
# ============================================================


# 4.1 Generate unique task ID
def generate_task_id(username):
    """Generate a unique task ID for a user."""
    tasks = load_tasks(username)
    if not tasks:
        return 1
    # Find the maximum existing ID and add 1
    max_id = max(int(task["task_id"]) for task in tasks)
    return max_id + 1


# 4.2 Load all tasks for a specific user
def load_tasks(username):
    """Load all tasks for a specific user from their task file."""
    file_path = get_user_tasks_file_path(username)
    tasks = read_csv_file(file_path)
    # Convert task_id to int for proper handling
    for task in tasks:
        task["task_id"] = int(task["task_id"])
    return tasks


# 4.3 Save all tasks for a specific user
def save_tasks(username, tasks):
    """Save all tasks for a specific user to their task file."""
    file_path = get_user_tasks_file_path(username)
    write_csv_file(file_path, tasks, ["task_id", "description", "status"])


# 4.4 Task data structure is a dictionary with: task_id, description, status
# Example: {'task_id': 1, 'description': 'Buy groceries', 'status': 'Pending'}


# ============================================================
# FEATURE 5: Add Task Functionality
# ============================================================


# 5.1 Add task (programmatic version for testing)
def add_task_programmatic(username, description):
    """
    Add a task programmatically.
    Returns the task ID if successful.
    """
    task_id = generate_task_id(username)
    tasks = load_tasks(username)

    new_task = {"task_id": task_id, "description": description, "status": "Pending"}

    tasks.append(new_task)
    save_tasks(username, tasks)
    return task_id


# 5.1 Add task (interactive version)
def add_task():
    """Add a task interactively for the current logged-in user."""
    global current_user

    if current_user is None:
        print("Error: You must be logged in to add tasks.")
        return None

    print("\n=== Add a Task ===")
    description = input("Enter task description: ").strip()

    if not description:
        print("Error: Task description cannot be empty.")
        return None

    task_id = add_task_programmatic(current_user, description)
    print(f"Task added successfully! Task ID: {task_id}")
    return task_id


# ============================================================
# FEATURE 6: View Tasks Functionality
# ============================================================


# 6.1 Format a single task for display
def format_task(task):
    """Format a single task for display."""
    return f"[{task['task_id']}] {task['description']} - {task['status']}"


# 6.2 View tasks (interactive version)
def view_tasks():
    """View all tasks for the current logged-in user."""
    global current_user

    if current_user is None:
        print("Error: You must be logged in to view tasks.")
        return

    tasks = load_tasks(current_user)

    print("\n=== Your Tasks ===")
    if not tasks:
        print("You have no tasks.")
        return

    for task in tasks:
        print(format_task(task))


# ============================================================
# FEATURE 7: Mark Task as Completed Functionality
# ============================================================


# 7.1 Find a task by ID
def find_task_by_id(tasks, task_id):
    """Find a task by its ID in the task list. Returns the task or None."""
    for task in tasks:
        if task["task_id"] == task_id:
            return task
    return None


# 7.2 Mark task as completed (programmatic version for testing)
def mark_task_completed_programmatic(username, task_id):
    """
    Mark a task as completed programmatically.
    Returns True if successful, False if task not found.
    """
    tasks = load_tasks(username)
    task = find_task_by_id(tasks, task_id)

    if task is None:
        return False

    task["status"] = "Completed"
    save_tasks(username, tasks)
    return True


# 7.2 & 7.3 Mark task as completed (interactive version)
def mark_task_completed():
    """Mark a task as completed interactively."""
    global current_user

    if current_user is None:
        print("Error: You must be logged in to update tasks.")
        return False

    tasks = load_tasks(current_user)

    if not tasks:
        print("You have no tasks to mark as completed.")
        return False

    # Show current tasks
    print("\n=== Your Tasks ===")
    for task in tasks:
        print(format_task(task))

    try:
        task_id = int(input("\nEnter the Task ID to mark as completed: "))
    except ValueError:
        print("Error: Invalid Task ID. Please enter a number.")
        return False

    task = find_task_by_id(tasks, task_id)

    if task is None:
        print(f"Error: Task with ID {task_id} not found.")
        return False

    if task["status"] == "Completed":
        print(f"Task {task_id} is already marked as completed.")
        return False

    task["status"] = "Completed"
    save_tasks(current_user, tasks)
    print(f"Task {task_id} has been marked as completed!")
    return True


# ============================================================
# FEATURE 8: Delete Task Functionality
# ============================================================


# 8.1 Delete task (programmatic version for testing)
def delete_task_programmatic(username, task_id):
    """
    Delete a task programmatically.
    Returns True if successful, False if task not found.
    """
    tasks = load_tasks(username)
    task = find_task_by_id(tasks, task_id)

    if task is None:
        return False

    tasks.remove(task)
    save_tasks(username, tasks)
    return True


# 8.1 & 8.2 Delete task (interactive version)
def delete_task():
    """Delete a task interactively."""
    global current_user

    if current_user is None:
        print("Error: You must be logged in to delete tasks.")
        return False

    tasks = load_tasks(current_user)

    if not tasks:
        print("You have no tasks to delete.")
        return False

    # Show current tasks
    print("\n=== Your Tasks ===")
    for task in tasks:
        print(format_task(task))

    try:
        task_id = int(input("\nEnter the Task ID to delete: "))
    except ValueError:
        print("Error: Invalid Task ID. Please enter a number.")
        return False

    task = find_task_by_id(tasks, task_id)

    if task is None:
        print(f"Error: Task with ID {task_id} not found.")
        return False

    tasks.remove(task)
    save_tasks(current_user, tasks)
    print(f"Task {task_id} has been deleted!")
    return True


# ============================================================
# FEATURE 9: Task Manager Menu (Post-Login)
# ============================================================


# 9.1 Display task manager menu options
def display_task_menu():
    """Display the task manager menu options."""
    print("\n=== Task Manager Menu ===")
    print("1. Add a Task")
    print("2. View Tasks")
    print("3. Mark a Task as Completed")
    print("4. Delete a Task")
    print("5. Logout")


# 9.2 Get and validate menu selection
def get_menu_choice(min_val, max_val):
    """Get and validate user menu selection."""
    try:
        choice = int(input("Enter your choice: "))
        if min_val <= choice <= max_val:
            return choice
        else:
            print(f"Please enter a number between {min_val} and {max_val}.")
            return None
    except ValueError:
        print("Invalid input. Please enter a number.")
        return None


# 9.3 Task manager menu loop
def task_manager_menu():
    """Main task manager menu loop."""
    global current_user

    while True:
        display_task_menu()
        choice = get_menu_choice(1, 5)

        if choice is None:
            continue

        if choice == 1:
            add_task()
        elif choice == 2:
            view_tasks()
        elif choice == 3:
            mark_task_completed()
        elif choice == 4:
            delete_task()
        elif choice == 5:
            print(f"Goodbye, {current_user}!")
            current_user = None
            break


# ============================================================
# FEATURE 10: Authentication Menu (Entry Point)
# ============================================================


# 10.1 Display authentication menu options
def display_auth_menu():
    """Display the authentication menu options."""
    print("\n=== Task Manager - Authentication ===")
    print("1. Register")
    print("2. Login")
    print("3. Exit")


# 10.2 Authentication menu loop
def auth_menu():
    """Main authentication menu loop."""
    global current_user

    while True:
        display_auth_menu()
        choice = get_menu_choice(1, 3)

        if choice is None:
            continue

        if choice == 1:
            register_user()
        elif choice == 2:
            username = login_user()
            if username:
                task_manager_menu()
        elif choice == 3:
            print("Thank you for using Task Manager. Goodbye!")
            break


# ============================================================
# FEATURE 11: Main Application Entry Point
# ============================================================


def main():
    """Main application entry point."""
    print("=" * 50)
    print("   Welcome to Task Manager with User Authentication")
    print("=" * 50)

    # Initialize data directory
    init_data_directory()

    # Launch authentication menu
    auth_menu()


if __name__ == "__main__":
    main()
