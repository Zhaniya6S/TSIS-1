from connect import connect
import csv
import json
import os

def init_database():
    conn = connect()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS phonebook (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(50) NOT NULL
            )
        """)
        cur.execute("CREATE INDEX IF NOT EXISTS idx_phonebook_name ON phonebook(name)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_phonebook_phone ON phonebook(phone)")
        conn.commit()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cur.close()
        conn.close()

def insert_or_update():
    try:
        name = input("Enter name: ").strip()
        phone = input("Enter phone: ").strip()
        if not name or not phone:
            print("Name and phone cannot be empty!")
            return
        conn = connect()
        cur = conn.cursor()
        cur.execute("CALL upsert_contact(%s, %s)", (name, phone))
        conn.commit()
        print(f"Contact '{name}' successfully added/updated")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def insert_from_csv():
    try:
        conn = connect()
        cur = conn.cursor()
        if not os.path.exists('contacts.csv'):
            print("contacts.csv file not found!")
            return
        with open('contacts.csv', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            count = 0
            for row in reader:
                if len(row) >= 2 and row[0].strip() and row[1].strip():
                    cur.execute("CALL upsert_contact(%s, %s)", (row[0].strip(), row[1].strip()))
                    count += 1
        conn.commit()
        print(f"Processed contacts from CSV: {count}")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def search_by_pattern():
    try:
        pattern = input("Enter name or phone part to search: ").strip()
        if not pattern:
            print("Pattern cannot be empty!")
            return
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM get_contacts_by_pattern(%s)", (pattern,))
        results = cur.fetchall()
        if results:
            print(f"\nFound {len(results)} contact(s):")
            print("-" * 40)
            for i, r in enumerate(results, 1):
                print(f"{i}. Name: {r[0]}, Phone: {r[1]}")
            print("-" * 40)
        else:
            print("No contacts found")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def show_paged():
    try:
        limit = int(input("Records per page: "))
        offset = int(input("Offset (how many to skip): "))
        if limit <= 0 or offset < 0:
            print("Records per page must be positive, offset must be non-negative")
            return
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM get_contacts_paginated(%s, %s)", (limit, offset))
        results = cur.fetchall()
        if results:
            print(f"\nShowing {len(results)} contact(s):")
            print("-" * 40)
            for i, r in enumerate(results, 1):
                print(f"{i}. Name: {r[0]}, Phone: {r[1]}")
            print("-" * 40)
            cur.execute("SELECT COUNT(*) FROM phonebook")
            total = cur.fetchone()[0]
            print(f"Total contacts in database: {total}")
        else:
            print("No contacts to display")
    except ValueError:
        print("Please enter valid numbers!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def delete_contact():
    try:
        val = input("Enter name or phone to delete: ").strip()
        if not val:
            print("Value cannot be empty!")
            return
        conn = connect()
        cur = conn.cursor()
        cur.execute("CALL delete_contact_proc(%s)", (val,))
        conn.commit()
        print(f"Contact(s) with '{val}' successfully deleted")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def bulk_insert():
    try:
        print("\n   Bulk Insert Contacts   ")
        print("Enter contacts in format: name,phone")
        print("Enter empty line to finish")
        contacts = []
        while True:
            entry = input("Contact (name,phone): ").strip()
            if not entry:
                break
            parts = entry.split(',')
            if len(parts) >= 2:
                name = parts[0].strip()
                phone = parts[1].strip()
                if name and phone:
                    contacts.append((name, phone))
                else:
                    print("Name and phone cannot be empty!")
            else:
                print("Invalid format. Use: name,phone")
        if contacts:
            conn = connect()
            cur = conn.cursor()
            for name, phone in contacts:
                cur.execute("CALL upsert_contact(%s, %s)", (name, phone))
            conn.commit()
            print(f"Bulk insert completed for {len(contacts)} contact(s)")
        else:
            print("No contacts entered")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def show_all_contacts():
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT name, phone FROM phonebook ORDER BY id")
        results = cur.fetchall()
        if results:
            print(f"\n{'='*50}")
            print(f"ALL CONTACTS (Total: {len(results)})")
            print(f"{'='*50}")
            for i, r in enumerate(results, 1):
                print(f"{i}. Name: {r[0]}, Phone: {r[1]}")
            print(f"{'='*50}")
        else:
            print("No contacts found in database")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def add_phone_to_contact():
    try:
        name = input("Contact name: ").strip()
        phone = input("Phone number: ").strip()
        ptype = input("Type (home/work/mobile): ").strip().lower()
        if ptype not in ('home', 'work', 'mobile'):
            print("Type must be: home, work, or mobile")
            return
        conn = connect()
        cur = conn.cursor()
        cur.execute("CALL add_phone(%s, %s, %s)", (name, phone, ptype))
        conn.commit()
        print(f"Phone added to {name}")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def move_contact_to_group():
    try:
        name = input("Contact name: ").strip()
        group = input("Group name: ").strip()
        conn = connect()
        cur = conn.cursor()
        cur.execute("CALL move_to_group(%s, %s)", (name, group))
        conn.commit()
        print(f"{name} moved to {group}")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def search_contacts_extended():
    try:
        query = input("Search query: ").strip()
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM search_contacts(%s)", (query,))
        results = cur.fetchall()
        if results:
            print(f"\nFound {len(results)} result(s):")
            print("=" * 70)
            for r in results:
                print(f"Name: {r[0]}")
                print(f"Email: {r[1] or '—'}")
                print(f"Birthday: {r[2] or '—'}")
                print(f"Group: {r[3] or '—'}")
                print(f"Phones: {r[4] or '—'}")
                print("-" * 40)
        else:
            print("No contacts found")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def export_to_json():
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.name, c.email, c.birthday::text, g.name,
                   json_agg(json_build_object('phone', p.phone, 'type', p.type))
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, g.name
        """)
        contacts = []
        for row in cur.fetchall():
            contact = {
                'name': row[0],
                'email': row[1],
                'birthday': row[2],
                'group': row[3],
                'phones': [p for p in row[4] if p and p['phone']] if row[4] else []
            }
            contacts.append(contact)
        with open('export_contacts.json', 'w', encoding='utf-8') as f:
            json.dump(contacts, f, indent=2, ensure_ascii=False)
        print(f"Exported {len(contacts)} contacts to export_contacts.json")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def import_from_json():
    try:
        if not os.path.exists('export_contacts.json'):
            print("export_contacts.json not found")
            return
        with open('export_contacts.json', 'r', encoding='utf-8') as f:
            contacts = json.load(f)
        conn = connect()
        cur = conn.cursor()
        for contact in contacts:
            cur.execute("SELECT id FROM contacts WHERE name = %s", (contact['name'],))
            exists = cur.fetchone()
            if exists:
                choice = input(f"Contact '{contact['name']}' exists. Skip/Overwrite? (s/o): ").strip().lower()
                if choice == 's':
                    continue
                elif choice == 'o':
                    cur.execute("DELETE FROM contacts WHERE name = %s", (contact['name'],))
            group_name = contact.get('group')
            if group_name:
                cur.execute("SELECT id FROM groups WHERE name = %s", (group_name,))
                group = cur.fetchone()
                if not group:
                    cur.execute("INSERT INTO groups (name) VALUES (%s) RETURNING id", (group_name,))
                    group_id = cur.fetchone()[0]
                else:
                    group_id = group[0]
            else:
                group_id = None
            cur.execute("""
                INSERT INTO contacts (name, email, birthday, group_id)
                VALUES (%s, %s, %s, %s) RETURNING id
            """, (contact['name'], contact.get('email'), contact.get('birthday'), group_id))
            contact_id = cur.fetchone()[0]
            for phone in contact.get('phones', []):
                if phone.get('phone'):
                    cur.execute("""
                        INSERT INTO phones (contact_id, phone, type)
                        VALUES (%s, %s, %s)
                    """, (contact_id, phone['phone'], phone.get('type', 'mobile')))
        conn.commit()
        print(f"Imported {len(contacts)} contacts")
    except Exception as e:
        print(f"Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()

def menu():
    init_database()
    while True:
        print("\n" + "=" * 50)
        print(" PHONEBOOK MENU")
        print("=" * 50)
        print("1 - Add/Update contact")
        print("2 - Add from CSV file")
        print("3 - Show with pagination")
        print("4 - Search by pattern")
        print("5 - Delete contact")
        print("6 - Bulk insert")
        print("7 - Show all contacts")
        print("8 - Add phone to contact")
        print("9 - Move contact to group")
        print("10 - Extended search")
        print("11 - Export to JSON")
        print("12 - Import from JSON")
        print("0 - Exit")
        print("-" * 50)
        choice = input("Choose an option: ")
        if choice == "1":
            insert_or_update()
        elif choice == "2":
            insert_from_csv()
        elif choice == "3":
            show_paged()
        elif choice == "4":
            search_by_pattern()
        elif choice == "5":
            delete_contact()
        elif choice == "6":
            bulk_insert()
        elif choice == "7":
            show_all_contacts()
        elif choice == "8":
            add_phone_to_contact()
        elif choice == "9":
            move_contact_to_group()
        elif choice == "10":
            search_contacts_extended()
        elif choice == "11":
            export_to_json()
        elif choice == "12":
            import_from_json()
        elif choice == "0":
            print("\nGoodbye!")
            break
        else:
            print("Invalid choice, please try again")

if __name__ == "__main__":
    menu()