from connect import connect

def init_extended_database():
    conn = connect()
    cur = conn.cursor()
    try:
        # Execute schema
        with open('schema.sql', 'r', encoding='utf-8') as f:
            cur.execute(f.read())
        
        # Execute procedures
        with open('procedures.sql', 'r', encoding='utf-8') as f:
            cur.execute(f.read())
        
        conn.commit()
        print("✅ Extended database schema and procedures created successfully")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    init_extended_database()