import os
from dotenv import load_dotenv
import mysql.connector
from mysql.connector import pooling

load_dotenv()

pool = pooling.MySQLConnectionPool(
    pool_name="propemi_pool",
    pool_size=5,
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "RealEstateEMI"),
)

def query(sql, params=None, one=False):
    conn = pool.get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close(); conn.close()
    return (rows[0] if rows else None) if one else rows

def execute(sql, params=None):
    conn = pool.get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    conn.commit()
    last_id = cur.lastrowid
    cur.close(); conn.close()
    return last_id
