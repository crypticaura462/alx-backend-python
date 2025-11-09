import time
import sqlite3
import functools

# --- with_db_connection (Copied from previous task for context) ---
def with_db_connection(func):
    """Decorator to establish a database connection and pass it as the first argument."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        conn = sqlite3.connect(':memory:')
        try:
            result = func(conn, *args, **kwargs)
            return result
        finally:
            conn.close()
    return wrapper

# --- The retry_on_failure Decorator ---
def retry_on_failure(retries=3, delay=1):
    """
    Decorator that retries the decorated function a specified number of times
    if it raises an exception.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            # Loop for the specified number of retries
            for attempt in range(retries):
                try:
                    # Attempt to run the decorated function
                    print(f"Attempting to run '{func.__name__}' (Attempt {attempt + 1}/{retries})...")
                    return func(*args, **kwargs)
                except Exception as e:
                    # If it fails, save the exception and log the failure
                    last_exception = e
                    print(f"   --> Failed due to: {type(e).__name__}. Retrying in {delay} second(s)...")
                    # Wait for the specified delay before the next attempt
                    time.sleep(delay)
            
            # If the loop finishes without success, raise the last exception
            print(f"**Failed after {retries} attempts.**")
            raise last_exception
            
        return wrapper
    return decorator

# --- Setup and Global Counter for Simulation ---
# Global counter to track attempts and simulate a failure that eventually succeeds
ATTEMPT_COUNT = 0 
SUCCESS_ON_ATTEMPT = 3 # The function will only succeed on the 3rd attempt

# --- The Function to Decorate ---
@with_db_connection
@retry_on_failure(retries=3, delay=1)
def fetch_users_with_retry(conn):
    """
    Simulates a flaky database connection that only succeeds on the third attempt.
    """
    global ATTEMPT_COUNT
    ATTEMPT_COUNT += 1
    
    # Check if the current attempt is the one that should succeed
    if ATTEMPT_COUNT < SUCCESS_ON_ATTEMPT:
        # Simulate an exception (e.g., a connection error or a temporary lock)
        raise sqlite3.OperationalError("Database is temporarily unavailable.")
    
    # This code only runs if the function succeeds (ATTEMPT_COUNT >= SUCCESS_ON_ATTEMPT)
    cursor = conn.cursor()
    # Simple setup if needed, but the focus is on the retry logic
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER)")
    cursor.execute("SELECT * FROM users")
    return cursor.fetchall()

# --- Demonstration ---
print("#### attempt to fetch users with automatic retry on failure ####")
try:
    users = fetch_users_with_retry()
    print(f"\n✅ Successfully fetched users! Succeeded on attempt {ATTEMPT_COUNT}.")
    
except Exception as e:
    # This block executes only if all 3 retries failed
    print(f"\n❌ Failed to execute fetch_users_with_retry after all retries.")
    
print(f"Total attempts made: {ATTEMPT_COUNT}")