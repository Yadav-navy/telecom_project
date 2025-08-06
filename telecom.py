import sqlite3
import matplotlib.pyplot as plt
import csv
from collections import defaultdict


class TelecomDB:
    def __init__(self, db_name='telecom_data3.db'):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                data_limit_mb INTEGER NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS usage (
                user_id INTEGER,
                date TEXT,
                data_used_mb INTEGER,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')

        self.conn.commit()

    def insert_sample_data(self):
        cursor = self.conn.cursor()

        # Insert users
        users = [
            (1, 'Alice', 3000),
            (2, 'Bob', 2000),
            (3, 'Charlie', 1500)
        ]
        cursor.executemany("INSERT OR IGNORE INTO users (id, name, data_limit_mb) VALUES (?, ?, ?)", users)

        # Insert usage data
        usage_entries = [
            (1, '2025-08-01', 316),
            (1, '2025-08-02', 495),
            (1, '2025-08-03', 618),
            (2, '2025-08-01', 459),
            (2, '2025-08-02', 542),
            (2, '2025-08-03', 438),
            (3, '2025-08-01', 200),
            (3, '2025-08-02', 250),
            (3, '2025-08-03', 1100)
        ]
        cursor.executemany("INSERT INTO usage (user_id, date, data_used_mb) VALUES (?, ?, ?)", usage_entries)

        self.conn.commit()

    def get_users(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users")
        return cursor.fetchall()

    def get_usage_for_user(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT date, data_used_mb FROM usage WHERE user_id = ?", (user_id,))
        return cursor.fetchall()

    def print_all_tables(self):
        cursor = self.conn.cursor()

        print("\n--- USERS TABLE ---")
        for row in cursor.execute("SELECT * FROM users"):
            print(row)

        print("\n--- USAGE TABLE ---")
        for row in cursor.execute("SELECT * FROM usage"):
            print(row)
            
    def clear_data(self):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM usage;")
        cursor.execute("DELETE FROM users;")
        self.conn.commit()
        print("✅ All data cleared.")
        



# === Class to Monitor Data Usage ===
class DataUsageMonitor:
    def __init__(self, db):
        self.db = db

    def check_usage(self):
        users = self.db.get_users()

        for user_id, name, limit in users:
            usage_list = self.db.get_usage_for_user(user_id)
            total_usage = 0

            for date, used_today in usage_list:
                total_usage += used_today
                print(f"{name} on {date}: Used = {used_today} MB | Total = {total_usage} / {limit} MB")

            if total_usage > limit:
                print(f"⚠️ ALERT: {name} has exceeded their data limit!")
            elif total_usage > 0.9 * limit:
                print(f"⚠️ WARNING: {name} has used 90% of their data limit.")
                
    def plot_usage(self, user_id):
        usage = self.db.get_usage_for_user(user_id)
        if usage:
            dates, values = zip(*usage)
            plt.figure(figsize=(8, 4))
            plt.plot(dates, values, marker='o')
            plt.title(f'Data Usage for User ID {user_id}')
            plt.xlabel('Date')
            plt.ylabel('Data Used (MB)')
            plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()
            


    def export_usage_to_csv(self, filename='usage_report.csv'):
        cursor = self.db.conn.cursor()

        # Get user data limits
        cursor.execute("SELECT id, name, data_limit_mb FROM users")
        users = cursor.fetchall()
        user_limits = {uid: limit for uid, _, limit in users}
        user_names = {uid: name for uid, name, _ in users}

        # Get usage records
        cursor.execute("SELECT user_id, date, data_used_mb FROM usage ORDER BY user_id, date")
        usage_rows = cursor.fetchall()

        # Track cumulative usage
        cumulative_usage = defaultdict(int)

        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Name', 'Date', 'Data Used (MB)', 'Data Left (MB)'])

            for user_id, date, used in usage_rows:
                cumulative_usage[user_id] += used
                data_left = user_limits[user_id] - cumulative_usage[user_id]
                writer.writerow([
                    user_names[user_id],
                    date,
                    used,
                    data_left
                ])

        print(f"Exported usage data with data left to {filename}")

def main():
    db = TelecomDB()
    db.insert_sample_data()
    db.print_all_tables()

    monitor = DataUsageMonitor(db)
    monitor.check_usage()
    #monitor.plot_usage(1)  
    #monitor.export_usage_to_csv()

if __name__ == "__main__":
    main()
