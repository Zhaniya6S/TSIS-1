from connect import connect
import csv
import json
import os

# ========== INITIALIZATION ==========

def init_database():
    """Initialize database tables (legacy phonebook table)"""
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
        print("Database structure ready")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cur.close()
        conn.close()


# ========== LEGACY FUNCTIONS (Practice 7-8) ==========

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
        
    except FileNotFoundError:
        print("contacts.csv file not found!")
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
    """Show all contacts from legacy phonebook table"""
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


# ========== NEW FUNCTIONS FOR TSIS 1 ==========

def add_phone_to_contact():
    """Add phone number to existing contact"""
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
        print(f"✅ Phone added to {name}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def move_contact_to_group():
    """Move contact to a group"""
    try:
        name = input("Contact name: ").strip()
        group = input("Group name (Family/Work/Friend/Other or new): ").strip()
        
        conn = connect()
        cur = conn.cursor()
        cur.execute("CALL move_to_group(%s, %s)", (name, group))
        conn.commit()
        print(f"✅ {name} moved to {group}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def search_contacts_extended():
    """Search by name, email, or any phone number"""
    try:
        query = input("Search query: ").strip()
        
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM search_contacts(%s)", (query,))
        results = cur.fetchall()
        
        if results:
            print(f"\n🔍 Found {len(results)} result(s):")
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
        print(f"❌ Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def filter_by_group():
    """Show contacts filtered by group"""
    try:
        group = input("Group name: ").strip()
        
        conn = connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.name, c.email, c.birthday, 
                   STRING_AGG(p.phone || ' (' || p.type || ')', ', ')
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            WHERE g.name = %s
            GROUP BY c.id
            ORDER BY c.name
        """, (group,))
        results = cur.fetchall()
        
        if results:
            print(f"\n📁 Group: {group} ({len(results)} contacts)")
            print("-" * 50)
            for r in results:
                phones_str = r[3] if r[3] else "no phones"
                print(f"  • {r[0]} | {r[1] or 'no email'} | {phones_str}")
        else:
            print(f"No contacts in group '{group}'")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def export_to_json():
    """Export all contacts to JSON file"""
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                c.name, c.email, c.birthday::text, g.name as group_name,
                json_agg(json_build_object('phone', p.phone, 'type', p.type)) as phones
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, g.name
            ORDER BY c.name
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
        
        print(f"✅ Exported {len(contacts)} contacts to export_contacts.json")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def import_from_json():
    """Import contacts from JSON with duplicate handling"""
    try:
        if not os.path.exists('export_contacts.json'):
            print("export_contacts.json not found")
            return
            
        with open('export_contacts.json', 'r', encoding='utf-8') as f:
            contacts = json.load(f)
        
        conn = connect()
        cur = conn.cursor()
        
        for contact in contacts:
            # Check if contact exists
            cur.execute("SELECT id FROM contacts WHERE name = %s", (contact['name'],))
            exists = cur.fetchone()
            
            if exists:
                choice = input(f"Contact '{contact['name']}' exists. Skip/Overwrite? (s/o): ").strip().lower()
                if choice == 's':
                    continue
                elif choice == 'o':
                    # Delete old contact and phones
                    cur.execute("DELETE FROM contacts WHERE name = %s", (contact['name'],))
            
            # Get or create group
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
            
            # Insert contact
            cur.execute("""
                INSERT INTO contacts (name, email, birthday, group_id)
                VALUES (%s, %s, %s, %s)
                RETURNING id
            """, (
                contact['name'],
                contact.get('email'),
                contact.get('birthday'),
                group_id
            ))
            contact_id = cur.fetchone()[0]
            
            # Insert phones
            for phone in contact.get('phones', []):
                if phone.get('phone'):
                    cur.execute("""
                        INSERT INTO phones (contact_id, phone, type)
                        VALUES (%s, %s, %s)
                    """, (contact_id, phone['phone'], phone.get('type', 'mobile')))
        
        conn.commit()
        print(f"✅ Imported {len(contacts)} contacts")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def sort_and_show():
    """Sort contacts by name, birthday, or date added"""
    print("\n📊 Sort by:")
    print("1 - Name")
    print("2 - Birthday")
    print("3 - Date added (created_at)")
    
    choice = input("Choice: ")
    
    sort_map = {
        '1': 'c.name',
        '2': 'c.birthday NULLS LAST',
        '3': 'c.created_at'
    }
    
    order_by = sort_map.get(choice, 'c.name')
    
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute(f"""
            SELECT c.name, c.email, c.birthday, g.name,
                   STRING_AGG(p.phone || ' (' || p.type || ')', ', ')
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, g.name
            ORDER BY {order_by}
        """)
        
        results = cur.fetchall()
        if results:
            print("\n" + "=" * 60)
            for i, r in enumerate(results, 1):
                print(f"{i}. {r[0]} | Group: {r[3] or '—'} | Birthday: {r[2] or '—'}")
            print("=" * 60)
        else:
            print("No contacts found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def show_all_extended():
    """Show all contacts from extended schema"""
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("""
            SELECT c.name, c.email, c.birthday, g.name,
                   STRING_AGG(p.phone || ' (' || p.type || ')', ', ')
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, g.name
            ORDER BY c.name
        """)
        
        results = cur.fetchall()
        if results:
            print(f"\n{'='*60}")
            print(f"📞 EXTENDED CONTACTS (Total: {len(results)})")
            print(f"{'='*60}")
            for i, r in enumerate(results, 1):
                print(f"{i}. Name: {r[0]}")
                print(f"   Email: {r[1] or '—'}")
                print(f"   Birthday: {r[2] or '—'}")
                print(f"   Group: {r[3] or '—'}")
                print(f"   Phones: {r[4] or '—'}")
                print("-" * 40)
        else:
            print("No contacts in extended database")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'cur' in locals():
            cur.close()
        if 'conn' in locals():
            conn.close()


def paginated_navigation():
    """Interactive paginated navigation using existing DB function"""
    try:
        limit = int(input("Records per page: "))
        if limit <= 0:
            print("Records per page must be positive")
            return
        
        page = 0
        while True:
            offset = page * limit
            
            conn = connect()
            cur = conn.cursor()
            cur.execute("SELECT * FROM get_contacts_paginated(%s, %s)", (limit, offset))
            results = cur.fetchall()
            
            # Get total count
            cur.execute("SELECT COUNT(*) FROM phonebook")
            total = cur.fetchone()[0]
            cur.close()
            conn.close()
            
            if not results:
                print("\nNo more contacts")
                break
            
            print(f"\n📄 Page {page + 1} (showing {len(results)} of {total} contacts)")
            print("-" * 40)
            for i, r in enumerate(results, 1):
                print(f"{i}. Name: {r[0]}, Phone: {r[1]}")
            print("-" * 40)
            
            if offset + limit >= total:
                print("🏁 End of list")
                break
            
            action = input("Next page (n), Quit (q): ").strip().lower()
            if action == 'n':
                page += 1
            elif action == 'q':
                break
            else:
                print("Invalid choice")
                
    except ValueError:
        print("Please enter valid numbers!")
    except Exception as e:
        print(f"Error: {e}")


# ========== MAIN MENU ==========

def menu():
    # Initialize legacy table
    init_database()
    
    # Show contact count
    try:
        conn = connect()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM phonebook")
        count = cur.fetchone()[0]
        cur.close()
        conn.close()
        
        if count == 0:
            print("\n📞 Legacy phonebook is empty!")
        else:
            print(f"\n📞 Legacy phonebook has {count} contact(s)")
    except:
        pass
    
    while True:
        print("\n" + "=" * 50)
        print(" PHONEBOOK (Practice 8 + TSIS 1)")
        print("=" * 50)
        print("=== LEGACY (Practice 7-8) ===")
        print("1 - Add/Update contact")
        print("2 - Add from CSV file")
        print("3 - Show with pagination")
        print("4 - Search by pattern")
        print("5 - Delete contact")
        print("6 - Bulk insert")
        print("7 - Show all contacts (legacy)")
        print("\n=== NEW (TSIS 1) ===")
        print("8 - Add phone to contact")
        print("9 - Move contact to group")
        print("10 - Extended search (all fields)")
        print("11 - Filter by group")
        print("12 - Sort contacts")
        print("13 - Export to JSON")
        print("14 - Import from JSON")
        print("15 - Show all extended contacts")
        print("16 - Paginated navigation (interactive)")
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
            filter_by_group()
        elif choice == "12":
            sort_and_show()
        elif choice == "13":
            export_to_json()
        elif choice == "14":
            import_from_json()
        elif choice == "15":
            show_all_extended()
        elif choice == "16":
            paginated_navigation()
        elif choice == "0":
            print("\nGoodbye!")
            break
        else:
            print("Invalid choice, please try again")


if __name__ == "__main__":
    menu()