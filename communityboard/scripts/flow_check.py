import os
import django
import traceback

# ensure project dir
BASE = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE)
import sys
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)
os.chdir(PROJECT_DIR)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'communityboard.settings')
django.setup()

from django.test import Client
from board.models import Community, Board, BoardMember
from django.contrib.auth import get_user_model

User = get_user_model()

out = []
client = Client()
client.defaults['HTTP_HOST'] = '127.0.0.1'

# helper
def try_get(path, name):
    try:
        r = client.get(path)
        out.append(f'GET {name} {path} -> {r.status_code}')
    except Exception as e:
        out.append(f'GET {name} {path} -> EXCEPTION: {e}')
        out.append(traceback.format_exc())

# pick first community if exists
community = Community.objects.first()
if not community:
    out.append('NO Community found; aborting flow check')
else:
    admin = community.admin
    out.append(f'Community {community.id} "{community.name}" admin={admin.username}')

    # force-login admin
    client.force_login(admin)
    try_get('/', 'home')
    try_get('/communities/', 'manage_communities')
    try_get(f'/community/{community.id}/', 'community_detail')
    try_get(f'/canvas/?community_id={community.id}', 'canvas_board')

    # if community has boards, test board endpoints
    board = community.boards.first()
    if board:
        out.append(f'Found board {board.id} "{board.name}" (admin {board.admin.username})')
        try_get(f'/board/{board.id}/', 'board_detail')
        try_get(f'/board/{board.id}/edit/', 'edit_board')
        try_get(f'/board/{board.id}/comment/', 'add_comment')
        try_get(f'/board/{board.id}/like/', 'toggle_like')
    else:
        out.append('No boards in community')

    client.logout()

    # try member flows: pick any user (not admin)
    member = User.objects.exclude(id=admin.id).first()
    if member:
        out.append(f'Testing as member {member.username}')
        client.force_login(member)
        try_get('/communities/', 'manage_communities (member)')
        try_get(f'/community/{community.id}/', 'community_detail (member)')
        client.logout()
    else:
        out.append('No non-admin users found to test as member')

# write output
with open('scripts/flow_check_output.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
print('Wrote scripts/flow_check_output.txt')
print('\n'.join(out))
