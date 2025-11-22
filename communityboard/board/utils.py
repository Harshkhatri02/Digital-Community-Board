from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from functools import wraps
from .models import BoardMember, Community
from django.db.models import Q

# ============================================================================
# Permission Helpers (query-based, single source of truth)
# ============================================================================

def is_admin(user):
    """Check if user is a global admin."""
    if not user.is_authenticated:
        return False
    # Treat Django staff/superuser as global admins as well
    if getattr(user, 'is_staff', False) or getattr(user, 'is_superuser', False):
        return True
    return BoardMember.objects.filter(user=user, role='admin').exists()


def is_moderator(user):
    """Check if user is a global moderator."""
    if not user.is_authenticated:
        return False
    return BoardMember.objects.filter(user=user, role='moderator').exists()


def is_member(user):
    """Check if user is a member (has any role)."""
    if not user.is_authenticated:
        return False
    return BoardMember.objects.filter(user=user).exists()


def is_community_admin(user, community):
    """Check if user is admin of a specific community."""
    if not user.is_authenticated or not community:
        return False
    return community.admin == user


def is_community_moderator(user, community):
    """Check if user is moderator in a specific community."""
    if not user.is_authenticated or not community:
        return False
    return BoardMember.objects.filter(
        user=user, 
        community=community, 
        role__in=['moderator', 'admin']
    ).exists()


def is_member_of_community(user, community):
    """Check if user is member of a specific community (at any level - community or board)."""
    if not user.is_authenticated or not community:
        return False
    return BoardMember.objects.filter(
        user=user
    ).filter(Q(community=community) | Q(board__community=community)).exists()


def get_community_role(user, community):
    """Get user's role in a specific community."""
    if not user.is_authenticated or not community:
        return None
    try:
        member = BoardMember.objects.get(user=user, community=community)
        return member.role
    except BoardMember.DoesNotExist:
        # fallback: find a board-scoped membership for boards under this community
        member = BoardMember.objects.filter(user=user, board__community=community).order_by('-joined_at').first()
        return member.role if member else None


def get_member_restriction(user, community):
    """Get user's restriction level in a specific community."""
    if not user.is_authenticated or not community:
        return None
    try:
        member = BoardMember.objects.get(user=user, community=community)
        return member.restriction
    except BoardMember.DoesNotExist:
        member = BoardMember.objects.filter(user=user, board__community=community).order_by('-joined_at').first()
        return member.restriction if member else None


# ============================================================================
# Permission Decorators
# ============================================================================

def admin_required(view_func):
    """Restrict view to global admins only."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_admin(request.user):
            return HttpResponseForbidden("Admin access required.")
        return view_func(request, *args, **kwargs)
    return wrapper


def moderator_or_admin_required(view_func):
    """Restrict view to moderators or admins."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not (is_moderator(request.user) or is_admin(request.user)):
            return HttpResponseForbidden("Moderator or admin access required.")
        return view_func(request, *args, **kwargs)
    return wrapper


def community_admin_required(view_func):
    """Restrict view to community admin. Expects community_id in URL kwargs."""
    @wraps(view_func)
    @login_required
    def wrapper(request, community_id, *args, **kwargs):
        try:
            community = Community.objects.get(id=community_id)
            if not is_community_admin(request.user, community):
                return HttpResponseForbidden("Community admin access required.")
        except Community.DoesNotExist:
            return HttpResponseForbidden("Community not found.")
        return view_func(request, community_id, *args, **kwargs)
    return wrapper


def member_of_community_required(view_func):
    """Restrict view to community members. Expects community_id in URL kwargs."""
    @wraps(view_func)
    @login_required
    def wrapper(request, community_id, *args, **kwargs):
        try:
            community = Community.objects.get(id=community_id)
            if not is_member_of_community(request.user, community):
                return HttpResponseForbidden("Community membership required.")
        except Community.DoesNotExist:
            return HttpResponseForbidden("Community not found.")
        return view_func(request, community_id, *args, **kwargs)
    return wrapper


def board_member_required(view_func):
    """Check if user is a member of the board's community or is the board admin."""
    @wraps(view_func)
    @login_required
    def wrapper(request, board_id, *args, **kwargs):
        try:
            from .models import Board
            board = Board.objects.get(id=board_id)
            
            # Allow if user is the board admin (owner)
            if board.admin == request.user:
                return view_func(request, board_id, *args, **kwargs)
            
            # Check if user is member of the board's community
            if board.community and not is_member_of_community(request.user, board.community):
                return HttpResponseForbidden("Community membership required to access this board.")
        except Board.DoesNotExist:
            return HttpResponseForbidden("Board not found!")
        return view_func(request, board_id, *args, **kwargs)
    return wrapper


# ============================================================================
# Content Permission Helpers (for model-level operations)
# ============================================================================

def can_edit_post(user, post):
    """Check if user can edit a post/board."""
    is_author = user == post.admin
    is_admin = is_admin(user)
    is_community_mod = is_community_moderator(user, post.community) if post.community else False
    return is_author or is_admin or is_community_mod


def can_moderate_comment(user, comment):
    """Check if user can moderate (delete/hide) a comment."""
    is_author = user == comment.author
    is_board_admin = comment.board.admin == user if comment.board else False
    is_community_mod = is_community_moderator(user, comment.board.community) if comment.board and comment.board.community else False
    is_global_admin = is_admin(user)
    return is_author or is_board_admin or is_community_mod or is_global_admin


def can_like_board(user, board, community):
    """Check if user's restriction allows liking."""
    if not community:
        return False
    restriction = get_member_restriction(user, community)
    return restriction == 'full_access'


def can_comment_on_board(user, board, community):
    """Check if user's restriction allows commenting."""
    if not community:
        return False
    restriction = get_member_restriction(user, community)
    return restriction in ['comment_only', 'full_access']


def can_view_board(user, board, community):
    """Check if user's restriction allows viewing."""
    if not community:
        return False
    restriction = get_member_restriction(user, community)
    return restriction in ['read_only', 'comment_only', 'full_access']
