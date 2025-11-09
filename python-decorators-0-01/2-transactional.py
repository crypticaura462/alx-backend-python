import sqlite3
import functools

# --- Define the with_db_connection decorator (as requested) ---
def with_db_connection(func):
    """Decorator to establish a database connection and pass it as the first argument."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Create an in-memory database for testing
        conn = sqlite3.connect(':memory:')
        
        # NOTE: A real application would typically connect to a persistent file:
        # conn = sqlite3.connect('my_database.db')
        
        try:
            # Pass the connection object as the first argument to the decorated function
            result = func(conn, *args, **kwargs)
            return result
        finally:
            # Ensure the connection is closed after the function executes
            conn.close()
            
    return wrapper

# --- Define the transactional decorator ---
def transactional(func):
    """
    Decorator that ensures the wrapped database operation runs inside a transaction.
    Commits on success, rolls back on exception.
    The decorated function MUST accept the database connection 'conn' as its 
    first argument.
    """
    @functools.wraps(func)
    def wrapper(conn, *args, **kwargs):
        try:
            # Call the decorated function
            result = func(conn, *args, **kwargs)
            # If successful, commit the transaction
            conn.commit()
            print(f"Transaction successful. Committed changes.")
            return result
        except Exception as e:
            # If an exception occurs, roll back the transaction
            conn.rollback()
            print(f"Transaction failed (Error: {e}). Rolled back changes.")
            # Re-raise the exception so the caller knows something went wrong
            raise 
            
    return wrapper

# --- Setup for demonstration ---
@with_db_connection
def setup_db(conn):
    """Setup function to create the table and initial user."""
    cursor = conn.cursor()
    # Create a table if it doesn't exist
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL
        )
    """)
    # Insert a dummy user
    cursor.execute("INSERT INTO users (id, email) VALUES (?, ?)", (1, 'initial_email@example.com'))
    conn.commit() # Commit the setup changes
    print("Database setup complete.")


# --- The Function to Decorate ---
@with_db_connection
@transactional
def update_user_email(conn, user_id, new_email):
    """Updates a user's email and returns the cursor for inspection."""
    cursor = conn.cursor()
    # Check for a condition that might cause an error for testing rollback
    if new_email == "RAISE_ERROR":
        # Simulate an error by attempting an invalid operation or simply raising one
        raise ValueError("Simulated failure for rollback test.")
        
    # The actual update operation
    cursor.execute("UPDATE users SET email = ? WHERE id = ?", (new_email, user_id))
    
    # We don't commit here; the @transactional decorator will handle it
    return cursor 


# --- Helper function to check the database state ---
@with_db_connection
def fetch_user_email(conn, user_id):
    """Fetches the current email for a user."""
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM users WHERE id = ?", (user_id,))
    result = cursor.fetchone()
    return result[0] if result else None

# --- Demonstration and Testing ---

# 1. Initial Setup
# Run setup_db once to initialize the table and the first user (id=1)
setup_db()
print(f"Initial email for user 1: **{fetch_user_email(user_id=1)}**")

print("\n--- Test 1: Successful Transaction (Commit) ---")
try:
    # Successful call: decorator will commit
    update_user_email(user_id=1, new_email='crawford_cartwright@hotmail.com')
except Exception as e:
    print(f"Test 1 caught an unexpected error: {e}")

# Check the database state after a successful commit
print(f"New email for user 1 after commit: **{fetch_user_email(user_id=1)}**")


print("\n--- Test 2: Failing Transaction (Rollback) ---")
try:
    # Failing call: the decorated function raises an error, decorator will rollback
    update_user_email(user_id=1, new_email='RAISE_ERROR')
except ValueError as e:
    print(f"Successfully caught the simulated error: **{e}**")
except Exception as e:
    print(f"Test 2 caught an unexpected error: {e}")

# Check the database state after a rollback
# The email should *not* be changed from the last committed value ('crawford_cartwright@hotmail.com')
print(f"Email for user 1 after rollback: **{fetch_user_email(user_id=1)}**")