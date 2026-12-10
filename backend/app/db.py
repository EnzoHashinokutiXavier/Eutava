# backend connection to the PostgreSQL database

import os # os reads environment variables from the .env file
from pathlib import Path # path works with file and folder paths
import psycopg # library to connect to PostgreSQL
from dotenv import load_dotenv

# loads environment variables from .env into the operating system environment
load_dotenv() 

# decision: no hardcoded folder paths or db url, so it runs dynamically on different machines

# path of the schema.sql file that contains the database schema
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql" 
# resolve() returns the absolute path of the current file
# parent returns the parent directory of the current file
# "schema.sql" is the name of the file that contains the database schema.

# variable that stores the database connection URL
DATABASE_URL = os.environ["DATABASE_URL"] # the url is a value saved in an environment variable

# function that returns a connection to the database
def get_connection():
    return psycopg.connect(DATABASE_URL) # connects to the database with the url

# function that initializes the database with the schema defined in the schema.sql file
def init_db():
    with get_connection() as conn: # get_connection() returns the database connection
        with conn.cursor() as cur: # .cursor() creates a cursor to execute SQL commands
            cur.execute(SCHEMA_PATH.read_text()) # executes on the cursor the SQL command contained in the schema.sql file

