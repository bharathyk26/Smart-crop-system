from flask_mysqldb import MySQL
import MySQLdb.cursors

mysql = MySQL()

def get_db():
    """Get database connection cursor"""
    from flask import g, current_app
    if 'db' not in g:
        g.db = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    return g.db

def execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
    """Execute a database query with error handling"""
    try:
        cursor = get_db()
        cursor.execute(query, params or ())
        
        if commit:
            from flask import current_app
            mysql.connection.commit()
            return cursor.lastrowid
        
        if fetch_one:
            return cursor.fetchone()
        
        if fetch_all:
            return cursor.fetchall()
            
        return cursor
    except Exception as e:
        print(f"Database error: {e}")
        if commit:
            mysql.connection.rollback()
        raise e

def init_db(app):
    """Initialize database with the app"""
    mysql.init_app(app)
    return mysql
