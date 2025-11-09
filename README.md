ALX Backend Python: Database Decorators

This repository contains solutions for implementing robust Python decorators designed to enhance database interaction using the sqlite3 module.

The core objective was to create reusable functions (decorators) that wrap database operations to handle common concerns such as connection management, error handling, logging, transactions, retries, and caching.

Implemented Decorators

The following files contain the final, complete decorator implementations:

File

Decorator Name

Functionality

0-log_queries.py

@log_queries

Logs the execution of SQL statements.

1-with_db_connection.py

@with_db_connection

Manages the connection lifecycle (open and close).

2-transactional.py

@transactional

Ensures functions run within a transaction, committing on success or rolling back on exception.

3-retry_on_failure.py

@retry_on_failure

Automatically retries a failed function call up to N times with a delay.

4-cache_query.py

@cache_query

Caches the results of SELECT queries to avoid redundant database hits.
