import sqlite3
import functools
import logging
import sys

# Configure basic logging to standard output
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def log_queries(func):
    """
    Decorator to log SQL queries before they are executed.
    It assumes the query is passed as the first positional argument.
    """
    @functools.wraps(func)
    def wrapper(query, *args, **kwargs):
        # The query is expected to be the first positional argument
        logger.info(f"Executing query: '{query}'")
        
        # Call the original function
        return func(query, *args, **kwargs)

    return wrapper

# ### decorator to log SQL queries
# """YOUR CODE GOES HERE"""

@log_queries
def fetch_all_users(query):
    """Fetches all users using a direct query (for demonstration)."""
    # Note: In a real app, you'd want to use the connection handler from the previous task.
    # We are including connection logic here only to make the example runnable/testable.
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute(query)
        results = cursor.fetchall()
        return results
    finally:
        conn.close()