#!/usr/bin/env python
import os
import sys
import django

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'communityboard'))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'communityboard.settings')
django.setup()

from board.models import Community, BoardMember, User, Board
from board.utils import is_member_of_community

print("=" * 60)
print("MEMBER ACCESS DEBUG")
print("=" * 60)

member = User.objects.get(username='Harsh02')
print(f"\nMember: {member.username} (id={member.id})")

print("\n" + "=" * 60)
print("COMMUNITIES HARSH02 IS IN")
print("=" * 60)
memberships = BoardMember.objects.filter(user=member, community__isnull=False).select_related('community', 'board')
for bm in memberships:
    print(f"  Community: {bm.community.name}, Board: {bm.board}, Role: {bm.role}")

print("\n" + "=" * 60)
print("BOARDS IN 'HARSH KHATRI' COMMUNITY")
print("=" * 60)
community = Community.objects.get(name='Harsh Khatri')
boards = Board.objects.filter(community=community)
for board in boards:
    print(f"\n  Board: {board.name} (id={board.id})")
    print(f"    Admin: {board.admin.username}")
    print(f"    Community: {board.community.name}")
    
    # Check if member has access
    is_member = is_member_of_community(member, community)
    print(f"    Harsh02 is community member? {is_member}")
    
    # Check BoardMember records for this board
    board_members = BoardMember.objects.filter(board=board)
    print(f"    Board members: {board_members.count()}")
    for bm in board_members:
        print(f"      - {bm.user.username} (role={bm.role})")
