import sqlite3
import functools

def with_db_connection(func):
    """
    Decorator that handles opening and closing a database connection.
    It passes the connection object as the first positional argument
    to the decorated function.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # 1. Open the connection
        conn = sqlite3.connect('users.db')
        try:
            # 2. Pass the connection (conn) as the first argument
            # The original function signature is def get_user_by_id(conn, user_id):
            result = func(conn, *args, **kwargs)
            # Commit changes if the function executed successfully (optional, but good practice)
            # conn.commit() 
            return result
        except Exception as e:
            # Optionally log the error or handle rollback
            # conn.rollback()
            raise e
        finally:
            # 3. Close the connection
            conn.close()

    return wrapper

@with_db_connection
def get_user_by_id(conn, user_id):