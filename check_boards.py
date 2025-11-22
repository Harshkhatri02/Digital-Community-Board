#!/usr/bin/env python
import os
import sys
import django

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'communityboard'))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'communityboard.settings')
django.setup()

from board.models import Community, Board, User

print("=" * 60)
print("BOARDS IN NEW COMMUNITY 'Hk'")
print("=" * 60)

community = Community.objects.get(id=2)
boards = Board.objects.filter(community=community)

print(f"Total boards in '{community.name}': {boards.count()}")
for board in boards:
    print(f"\n  Board: {board.name} (id={board.id})")
    print(f"    Admin: {board.admin.username}")
    print(f"    Status: {'Published' if board.is_published else 'Draft'}")
    print(f"    Created: {board.created_at}")
    print(f"    Published: {board.published_at}")
