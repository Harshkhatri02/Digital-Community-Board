import sqlite3
import os
BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, '..', 'db.sqlite3')
DB = os.path.abspath(DB)
print('DB path:', DB)
conn = sqlite3.connect(DB)
cur = conn.cursor()
board_ids = [1,2,4,5,6,7]
print('Boards:')
for bid in board_ids:
    cur.execute('SELECT id, name, community_id, admin_id, is_published FROM board_board WHERE id=?', (bid,))
    r = cur.fetchone()
    print(r)
conn.close()
