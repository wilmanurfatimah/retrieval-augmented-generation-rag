#!/usr/bin/env python3
"""Utility script to wipe the documents table for re-ingestion."""

import psycopg2
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASS


def clear_database():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASS,
            dbname=DB_NAME,
        )
        cur = conn.cursor()

        cur.execute("DELETE FROM documents;")
        conn.commit()

        cur.execute("SELECT COUNT(*) FROM documents;")
        count = cur.fetchone()[0]
        print(f"Database cleared. Records remaining: {count}")

        cur.close()
        conn.close()

    except Exception as e:
        print(f"Database error: {e}")


if __name__ == "__main__":
    clear_database()