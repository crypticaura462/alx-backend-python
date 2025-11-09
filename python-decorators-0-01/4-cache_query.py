import time
import sqlite3
import functools

# Global cache dictionary to store query results
query_cache = {}

# --- with_db_connection (Copied from previous task for context) ---
def with_db_connection(func):
    """Decorator to establish a database connection and pass it as the first argument."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        conn = sqlite3.connect(':memory:')
        try:
            # Pass the connection object as the first argument
            result = func(conn, *args, **kwargs)
            return result
        finally:
            conn.close()
    return wrapper

# --- The cache_query Decorator ---
def cache_query(func):
    """
    Decorator to cache the result of a database query based on the query string.
    The decorated function MUST accept 'conn' and 'query' as arguments.
    """
    @functools.wraps(func)
    def wrapper(conn, query):
        # 1. Check if the query is already in the cache
        if query in query_cache:
            print(f"**[Cache Hit]** Returning cached result for query: '{query[:30]}...'")
            return query_cache[query]
        
        # 2. If not in cache, execute the original function (database operation)
        print(f"**[Cache Miss]** Executing database query: '{query[:30]}...'")
        result = func(conn, query)
        
        # 3. Store the new result in the cache
        query_cache[query] = result
        
        return result
        
    return wrapper

# --- The Decorated Function ---
# @with_db_connection will ensure 'conn' is available
# @cache_query will handle the caching logic
@with_db_connection
@cache_query
def fetch_users_with_cache(conn, query):
    """Fetches users from the database, wrapped with caching."""
    cursor = conn.cursor()
    # Simulate a delay for a slow query to show caching effect
    time.sleep(0.5) 
    cursor.execute(query)
    return cursor.fetchall()

# --- Setup (To ensure the table exists) ---
@with_db_connection
def setup_db(conn):
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)")
    cursor.execute("INSERT INTO users (name) VALUES ('Alice'), ('Bob')")
    conn.commit()
    print("Database setup complete.")

# Run Setup
setup_db()

# --- Demonstration ---
query = "SELECT * FROM users"

print("\n#### First call will fetch the result (Cache Miss) ####")
users = fetch_users_with_cache(query=query)
print(f"Users found (Count: {len(users)})")

print("\n#### Second call will use the cached result (Cache Hit) ####")
# The function will run much faster this time
users_again = fetch_users_with_cache(query=query)
print(f"Users found (Count: {len(users_again)})")