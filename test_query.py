#!/usr/bin/env python
import os
import sys
import django

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'communityboard'))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'communityboard.settings')
django.setup()

from board.models import Community, BoardMember, User, Board

member = User.objects.get(username='Harsh02')
community = Community.objects.get(name='Harsh Khatri')
board = Board.objects.get(id=9)

print(f"Member: {member} (id={member.id})")
print(f"Community: {community} (id={community.id})")
print(f"Board: {board} (id={board.id})")
print(f"Board.community: {board.community} (id={board.community.id if board.community else 'None'})")

print("\nQuery: BoardMember.objects.filter(user=member, community=community)")
results = BoardMember.objects.filter(user=member, community=community)
print(f"Results: {results.count()}")
for bm in results:
    print(f"  - {bm.user.username} in {bm.community.name}, board={bm.board}")

print("\nDirect check:")
is_member = BoardMember.objects.filter(
    user=member, 
    community=community
).exists()
print(f"is_member_of_community result: {is_member}")
