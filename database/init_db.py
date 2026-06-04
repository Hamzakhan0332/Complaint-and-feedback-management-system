import os
import re
import pymysql
from urllib.parse import urlparse, unquote
from dotenv import load_dotenv

def init_database():
    print("Loading environment configuration...")
    load_dotenv()
    
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found in environment!")
        return

    print(f"DATABASE_URL: {db_url}")
    
    if "mysql" not in db_url:
        print("DATABASE_URL is not MySQL. Skipping MySQL initialization. SQLAlchemy will auto-initialize SQLite fallback if needed.")
        return

    # Parse MySQL connection details
    # Expected format: mysql+pymysql://user:password@host:port/database
    match = re.match(r"mysql\+pymysql://([^:]+):([^@]+)@([^:/]+):?(\d+)?/?(.*)", db_url)
    if not match:
        print("Could not parse DATABASE_URL. Please check format.")
        return
        
    username = unquote(match.group(1))
    password = unquote(match.group(2))
    host = match.group(3)
    port = int(match.group(4)) if match.group(4) else 3306
    db_name = match.group(5).split("?")[0] if match.group(5) else "complaint_db"

    print(f"Connecting to MySQL server at {host}:{port} as user '{username}'...")
    
    try:
        # Connect to MySQL Server without specifying a database first (to create it if missing)
        connection = pymysql.connect(
            host=host,
            port=port,
            user=username,
            password=password,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
    except Exception as e:
        print(f"Error connecting to MySQL: {e}")
        print("Please check that MySQL Server is running and credentials are correct.")
        return

    try:
        with connection.cursor() as cursor:
            # 1. Create the database
            print(f"Creating database '{db_name}' if not exists...")
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            cursor.execute(f"USE `{db_name}`;")
            
            # Helper to execute multi-statement SQL script
            def run_sql_file(filepath):
                print(f"Executing SQL file: {filepath}")
                if not os.path.exists(filepath):
                    print(f"File not found: {filepath}")
                    return False
                
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Remove SQL comments
                content = re.sub(r'--.*?\n', '\n', content)
                content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
                
                # Split queries by semicolon (excluding any semicolons inside quotes if possible)
                # A simple split by semicolon works well for these standard scripts
                queries = content.split(';')
                
                count = 0
                for query in queries:
                    q = query.strip()
                    if q:
                        cursor.execute(q)
                        count += 1
                
                print(f"Executed {count} statements successfully.")
                return True

            # 2. Run schema setup
            run_sql_file("database/complaint_db.sql")
            
            # 3. Run seeding
            run_sql_file("database/seed_data.sql")
            
            print("[SUCCESS] Database initialization and seeding completed successfully!")
            
    except Exception as e:
        print(f"An error occurred during database setup: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    init_database()
