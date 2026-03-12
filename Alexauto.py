#!/usr/bin/env python3
"""
Alexauto - iMessage Auto-Reply
Replies "Mousy" whenever the contact Mouse (+44 7963 599703) says "Franck".
"""

import sqlite3
import subprocess
import time
import os

CHAT_DB = os.path.expanduser("~/Library/Messages/chat.db")
MOUSE_PHONE = "+447963599703"
TRIGGER_WORD = "franck"
REPLY_MESSAGE = "Mousy"
POLL_INTERVAL = 3  # seconds

def get_last_message_id():
    """Get the most recent message ROWID from the database."""
    conn = sqlite3.connect(CHAT_DB)
    cursor = conn.cursor()
    cursor.execute("SELECT MAX(ROWID) FROM message")
    result = cursor.fetchone()[0]
    conn.close()
    return result or 0

def check_new_messages(last_id):
    """Check for new messages from Mouse containing 'Franck'."""
    conn = sqlite3.connect(CHAT_DB)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.ROWID, m.text, h.id
        FROM message m
        LEFT JOIN handle h ON m.handle_id = h.ROWID
        WHERE m.ROWID > ?
          AND m.is_from_me = 0
          AND h.id LIKE ?
    """, (last_id, f"%{MOUSE_PHONE}%"))
    messages = cursor.fetchall()
    conn.close()
    return messages

def send_imessage(phone, message):
    """Send an iMessage using AppleScript."""
    script = f'''
    tell application "Messages"
        set targetService to 1st account whose service type = iMessage
        set targetBuddy to participant "{phone}" of targetService
        send "{message}" to targetBuddy
    end tell
    '''
    subprocess.run(["osascript", "-e", script], check=True)

def main():
    print("Alexauto started!")
    print(f"Monitoring messages from Mouse ({MOUSE_PHONE})")
    print(f"Will reply '{REPLY_MESSAGE}' when '{TRIGGER_WORD}' is detected.")
    print("Press Ctrl+C to stop.\n")

    last_id = get_last_message_id()

    while True:
        try:
            messages = check_new_messages(last_id)
            for rowid, text, sender in messages:
                if text and TRIGGER_WORD in text.lower():
                    print(f"[TRIGGERED] Mouse said: {text}")
                    send_imessage(MOUSE_PHONE, REPLY_MESSAGE)
                    print(f"[SENT] Replied: {REPLY_MESSAGE}")
                last_id = max(last_id, rowid)
            time.sleep(POLL_INTERVAL)
        except KeyboardInterrupt:
            print("\nAlexauto stopped.")
            break
        except Exception as e:
            print(f"[ERROR] {e}")
            time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
