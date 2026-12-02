import sqlite3
import json


def create_db():
	connection = sqlite3.connect("memory.db")
	try:
		connection.execute(
			"CREATE TABLE IF NOT EXISTS memory (thread_id INTEGER, message TEXT)"
		)
		connection.commit()
	finally:
		connection.close()

        


def load_memory(thread_id):
	tid = str(thread_id)

	connection = sqlite3.connect("memory.db")
	try:
		cursor = connection.cursor()
		cursor.execute(
			"SELECT message FROM memory WHERE thread_id = ? ORDER BY rowid DESC LIMIT 1",
			(tid,),
		)
		row = cursor.fetchone()
		if not row or not row[0]:
			return None
		return json.loads(row[0])  # Returns a real list[dict]
	finally:
		connection.close()


        

def save_memory(thread_id, messages):
	tid = str(thread_id)  # Keep thread_id type consistent (always str)
	connection = sqlite3.connect("memory.db")
	try:
		cursor = connection.cursor()
		cursor.execute("SELECT 1 FROM memory WHERE thread_id = ?", (tid,))
		exists = cursor.fetchone()

		if exists:
			# Update the single existing row for this thread_id
			cursor.execute(
				"UPDATE memory SET message = ? WHERE thread_id = ?",
				(messages, tid),
			)
		else:
			# Insert a new row only on the first message of a thread
			cursor.execute(
				"INSERT INTO memory (thread_id, message) VALUES (?, ?)",
				(tid, messages),
			)
		connection.commit()
	finally:
		connection.close()


create_db()