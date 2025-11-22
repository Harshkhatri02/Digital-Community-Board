import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, '..', 'db.sqlite3')
DB = os.path.abspath(DB)
print('DB path:', DB)
conn = sqlite3.connect(DB)
cur = conn.cursor()
users = ['Harsh02', 'HarshKhatri02']
print('--- BoardMember rows (direct sqlite) ---')
for uname in users:
    cur.execute('SELECT id, username FROM auth_user WHERE username=?', (uname,))
    u = cur.fetchone()
    print('\nUser:', uname, '->', 'FOUND' if u else 'NOT FOUND')
    if not u:
        continue
    uid = u[0]
    cur.execute('SELECT id, user_id, community_id, board_id, role, restriction, joined_at FROM board_boardmember WHERE user_id=?', (uid,))
    rows = cur.fetchall()
    print('count', len(rows))
    for r in rows:
        print(f'id:{r[0]} user_id:{r[1]} community_id:{r[2]} board_id:{r[3]} role:{r[4]} restriction:{r[5]} joined:{r[6]}')
conn.close()
