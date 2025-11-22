#!/usr/bin/env python
import os
import sys
import django

# Add the communityboard directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'communityboard'))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'communityboard.settings')
django.setup()

from board.models import Community, BoardMember, User

print("=" * 60)
print("USERS")
print("=" * 60)
for u in User.objects.all():
    print(f"  {u.username} (staff={u.is_staff}, id={u.id})")

print("\n" + "=" * 60)
print("COMMUNITIES")
print("=" * 60)
for c in Community.objects.all():
    print(f"  {c.name} (admin={c.admin.username}, id={c.id})")

print("\n" + "=" * 60)
print("BOARD MEMBERS")
print("=" * 60)
for bm in BoardMember.objects.select_related('user').all():
    try:
        community_name = bm.community.name if bm.community_id else "NO COMMUNITY"
    except:
        community_name = "NO COMMUNITY"
    print(f"  {bm.user.username} in {community_name} (role={bm.role}, board={bm.board_id})")
