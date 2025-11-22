import os
import django

# Ensure working directory is the Django project package so imports work
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(base_dir)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'communityboard.settings')
django.setup()

from board.models import BoardMember, Community
from django.contrib.auth.models import User

users = ['Harsh02', 'HarshKhatri02']
output_lines = []
output_lines.append('--- BoardMember rows ---')
for uname in users:
    u = User.objects.filter(username=uname).first()
    output_lines.append(f'User: {uname} -> {"FOUND" if u else "NOT FOUND"}')
    if not u:
        continue
    rows = BoardMember.objects.filter(user=u)
    output_lines.append(f'count {rows.count()}')
    for m in rows:
        community_name = None
        if m.community_id:
            c = Community.objects.filter(id=m.community_id).first()
            community_name = c.name if c else None
        output_lines.append(
            f'id:{m.id} user:{m.user.username} community:{community_name} community_id:{m.community_id} board_id:{m.board_id} role:{m.role} restriction:{m.restriction} joined:{m.joined_at}'
        )

with open('scripts/inspect_output.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output_lines))
print('Wrote scripts/inspect_output.txt')
