"""
Создание базы данных и таблиц.
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from dotenv import load_dotenv
import os

load_dotenv()


def create_database():
    """Создаёт базу данных, если её нет."""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database="postgres",
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()

    db_name = os.getenv("DB_NAME")
    cur.execute(f"SELECT 1 FROM pg_catalog.pg_database WHERE datname = '{db_name}'")
    exists = cur.fetchone()
    if not exists:
        cur.execute(f"CREATE DATABASE {db_name}")
        print(f"База данных '{db_name}' создана.")
    else:
        print(f"База данных '{db_name}' уже существует.")

    cur.close()
    conn.close()


def create_tables():
    """Создаёт таблицы employers и vacancies."""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employers (
            id VARCHAR(20) PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            url TEXT,
            open_vacancies INT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS vacancies (
            id VARCHAR(20) PRIMARY KEY,
            employer_id VARCHAR(20) REFERENCES employers(id) ON DELETE CASCADE,
            name VARCHAR(255) NOT NULL,
            salary INT,
            url TEXT
        )
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("Таблицы созданы.")