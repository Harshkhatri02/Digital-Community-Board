#models is used for creating class tables, User is imported to link boards to users, uuid is used for generating unique share tokens
from django.db import models
from django.contrib.auth.models import User
import uuid

ROLE_CHOICES = [
    ('admin', 'Administrator'),
    ('moderator', 'Moderator'),
    ('member', 'Member'),
]

RESTRICTION_CHOICES = [
    ('read_only', 'Read Only'),
    ('comment_only', 'View & Comment'),
    ('full_access', 'Full Access (Like & Comment)'),
]

'''
django manage.py migrate creates the following tables:
auth_user
---------------------------------
id | username | password | email
first_name | last_name
is_active | is_staff | is_superuser
date_joined | last_login

'''

class Community(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    admin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='communities_admin')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Communities"

    def __str__(self):
        return self.name


class Board(models.Model):
    community = models.ForeignKey(Community, on_delete=models.CASCADE, related_name='boards', null=True, blank=True)
    name = models.CharField(max_length=100)
    # Its like textarea of html
    description = models.TextField(blank=True)
    #if one user is deleted on_delete params will delete all boards created by that user
    admin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='boards_admin')
    is_private = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # Publish fields
    is_published = models.BooleanField(default=False)
    # Requires max_length and unique to ensure each board has a distinct shareable link
    share_token = models.CharField(max_length=100, unique=True, blank=True, null=True)
    canvas_data = models.JSONField(default=dict, blank=True)  # Stores canvas elements
    published_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return self.name
    
    def generate_share_token(self):
        """Generate unique share token for board URL"""
        if not self.share_token:
            self.share_token = str(uuid.uuid4())[:16]
        return self.share_token
    
    def get_share_url(self, request):
        """Get full shareable URL for this board"""
        return request.build_absolute_uri(f'/board/view/{self.share_token}/')


class BoardMember(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    community = models.ForeignKey(Community, on_delete=models.CASCADE)
    board = models.ForeignKey(Board, on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    restriction = models.CharField(max_length=20, choices=RESTRICTION_CHOICES, default='full_access')
    joined_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'community')
    
    def __str__(self):
        return f"{self.user.username} in {self.community.name} - {self.role}"


class Like(models.Model):
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('board', 'user')
    
    def __str__(self):
        return f"{self.user.username} liked {self.board.name}"


class Comment(models.Model):
    board = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Comment by {self.author.username} on {self.board.name}"