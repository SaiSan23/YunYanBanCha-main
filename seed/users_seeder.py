# seeder for 使用者資料

def seed(cur):
    users = [
        ("alice@example.com", "password1", "Alice"),
        ("bob@example.com", "password2", "Bob"),
        ("carol@example.com", "password3", "Carol"),
        ("dave@example.com", "password4", "Dave"),
        ("eve@example.com", "password5", "Eve"),
    ]
    cur.executemany("INSERT INTO Users (email,password,name) VALUES (%s,%s,%s)", users)
    print("✅ Users seeded")
