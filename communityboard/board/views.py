from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
import json
from .models import Board, Like, Comment, BoardMember, Community
from .utils import board_member_required, admin_required, is_admin, is_community_admin, is_member_of_community
from .forms import BoardForm, BoardRegisterForm, CommunityForm, AddMemberForm
from django.db.models import Q

'''
🧠 Where is this context stored? (Very short)
✔ In the browser → sessionid cookie
✔ In the database → session data
✔ In Django request → request.user
'''
'''
⭐ Ultra-short summary

Request → URL → View → Model → View → Response → Browser
'''
# ✅ REGISTER
def register(request):
    from .models import Board, BoardMember
    if request.method == 'POST':
        form = BoardRegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            role = form.cleaned_data['role']
            user = User.objects.create_user(username=username, email=email, password=password)
            # Ensure one board exists (for single community)
            existing_board = Board.objects.first()
            if existing_board:
                board = existing_board
            else:
                # Create new board if none exists
                board = Board.objects.create(
                    id=1,
                    name='Main Community Board',
                    description='Welcome to the main notice board!',
                    admin=user,
                )
            # If user is first admin, set them as admin
            if role == 'admin' and not BoardMember.objects.filter(role='admin').exists():
                board.admin = user
                board.save()
            # Ensure community is set on BoardMember. If board.community is missing,
            # fall back to a community the user administers, or create one.
            community_for_member = getattr(board, 'community', None)
            if not community_for_member:
                community_for_member = Community.objects.filter(admin=user).first() or Community.objects.first()
                if not community_for_member:
                    community_for_member = Community.objects.create(name=f"{user.username} Community", description="Auto-created community", admin=user)

            # Use get_or_create to avoid duplicate user+community constraint
            BoardMember.objects.get_or_create(
                user=user,
                community=community_for_member,
                defaults={'board': board, 'role': role}
            )
            login(request, user)
            if role == 'admin':
                request.session['is_admin'] = True
                return redirect('manage_communities')  # Fixed: direct to communities landing
            request.session['is_admin'] = False
            return redirect('view_board_list')
    else:
        form = BoardRegisterForm()
    return render(request, 'auth/register.html', {'form': form})


# ✅ LOGIN
def login_view(request):
    """Handle user login with role-based redirect."""
    # Redirect already logged-in users to appropriate dashboard
    if request.user.is_authenticated:
        is_admin = BoardMember.objects.filter(user=request.user, role='admin').exists()
        if is_admin:
            return redirect('manage_communities')
        return redirect('view_board_list')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user:
            login(request, user)
            # Role-based redirect after successful login
            is_admin = BoardMember.objects.filter(user=user, role='admin').exists()
            if is_admin:
                return redirect('manage_communities')
            return redirect('view_board_list')
        
        return render(request, 'auth/login.html', {'error': 'Invalid credentials'})
    
    return render(request, 'auth/login.html')

@admin_required
def canvas_board(request):
    """Create a new board with canvas editor (admin only) or edit existing board"""
    # Check if editing existing board
    board_id = request.GET.get('board_id')
    if board_id:
        # Load existing board for editing
        board = get_object_or_404(Board, id=board_id)
        # Verify user is admin of this board
        if board.admin != request.user:
            messages.error(request, 'You do not have permission to edit this board.')
            return redirect('manage_communities')
    else:
        # Get optional community_id from query params for NEW board
        community_id = request.GET.get('community_id')
        community_for_board = None
        
        if community_id:
            try:
                community_for_board = Community.objects.get(id=community_id, admin=request.user)
            except Community.DoesNotExist:
                messages.error(request, 'Community not found or you do not have permission.')
                return redirect('manage_communities')
        
        # Create a NEW board
        board = Board.objects.create(
            name=f'Board {Board.objects.count() + 1}',
            description='New community board',
            admin=request.user,
            is_private=True,
            community=community_for_board,  # Attach to community if provided
        )
        
        # Ensure community exists for this board or use the one provided, or fallback
        community_for_member = community_for_board
        if not community_for_member:
            community_for_member = Community.objects.filter(admin=request.user).first() or Community.objects.first()
            if not community_for_member:
                community_for_member = Community.objects.create(name=f"{request.user.username} Community", description="Auto-created community", admin=request.user)
            # Update board to link it to the fallback community
            board.community = community_for_member
            board.save()

        # Add admin as board member with the community (use get_or_create due to unique constraint on user+community)
        board_member, created = BoardMember.objects.get_or_create(
            user=request.user,
            community=community_for_member,
            defaults={'board': board, 'role': 'admin'}
        )
        # If member already exists, ensure they have admin role
        if not created and board_member.role != 'admin':
            board_member.role = 'admin'
            board_member.save()
    
    # Empty canvas for new board or load existing canvas data
    canvas_data = board.canvas_data if board.canvas_data else {'elements': []}
    share_url = board.get_share_url(request) if board.is_published else None
    
    return render(request, 'canvas_board.html', {
        'board': board,
        'canvas_data': json.dumps(canvas_data),
        'share_url': share_url,
        'is_published': board.is_published,
    })


# ✅ MANAGE BOARDS (Admin - View/Edit Existing Boards)
@admin_required
def manage_boards(request):
    """Admin view to manage all their boards (legacy - now mostly board management within communities)"""
    # Get all boards where user is admin
    admin_boards = Board.objects.filter(admin=request.user).order_by('-created_at')

    # Handle search query
    search_query = request.GET.get('q', '')
    if search_query:
        admin_boards = admin_boards.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    for board in admin_boards:
        board.likes_count = board.likes.count()
        board.comments_count = board.comments.count()

    return render(request, 'manage_boards.html', {
        'boards': admin_boards,
        'search_query': search_query,
    })


# ✅ DELETE BOARD (Admin only)
@login_required
def delete_board(request, board_id):
    """Admin view to delete a board"""
    board = get_object_or_404(Board, id=board_id)
    
    # Check if user is admin of the board's community (or board admin)
    if board.community:
        is_community_admin = board.community.admin == request.user
    else:
        is_community_admin = False
    
    is_board_admin = board.admin == request.user
    
    if not (is_community_admin or is_board_admin):
        messages.error(request, 'You do not have permission to delete this board.')
        return redirect('manage_boards')
    
    if request.method == 'POST':
        board_name = board.name
        community_id = board.community.id if board.community else None
        board.delete()
        messages.success(request, f'Board "{board_name}" has been deleted successfully.')
        if community_id:
            return redirect('community_detail', community_id=community_id)
        return redirect('manage_boards')
    
    # If GET request, show confirmation (or redirect)
    if board.community:
        return redirect('community_detail', community_id=board.community.id)
    return redirect('manage_boards')


# ✅ EDIT BOARD (Admin - Edit Existing Board)
@login_required
def edit_board(request, board_id):
    """Admin view to edit an existing board"""
    board = get_object_or_404(Board, id=board_id)
    
    # Check if user is admin of the board's community (or board admin)
    if board.community:
        is_community_admin = board.community.admin == request.user
    else:
        is_community_admin = False
    
    is_board_admin = board.admin == request.user
    
    if not (is_community_admin or is_board_admin):
        return redirect('home')
    
    # Load existing canvas data
    canvas_data = board.canvas_data if board.canvas_data else {'elements': []}
    share_url = board.get_share_url(request) if board.is_published and board.share_token else None
    
    return render(request, 'canvas_board.html', {
        'board': board,
        'canvas_data': json.dumps(canvas_data),
        'share_url': share_url,
        'is_published': board.is_published,
    })


# ✅ PUBLISH BOARD
@login_required
@require_http_methods(["POST"])
def publish_board(request):
    """Publish canvas board - save canvas data and generate share URL"""
    if not is_admin(request.user):
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        import json as json_module
        body_data = json_module.loads(request.body.decode('utf-8'))
        board_id = body_data.get('board_id')
        
        if not board_id:
            return JsonResponse({'error': 'Board ID is required'}, status=400)
        
        board = get_object_or_404(Board, id=board_id)
        
        # Verify user is admin of this board's community or is board owner
        if board.community:
            is_community_admin = board.community.admin == request.user
        else:
            is_community_admin = False
        
        is_board_admin = board.admin == request.user
        
        if not (is_community_admin or is_board_admin):
            return JsonResponse({'error': 'Unauthorized'}, status=403)
        
        # Save canvas data
        canvas_data = body_data.get('canvas_data', {})
        board.canvas_data = canvas_data
        board.generate_share_token()
        board.is_published = True
        board.published_at = timezone.now()
        board.save()
        
        share_url = board.get_share_url(request)
        return JsonResponse({
            'success': True,
            'share_url': share_url,
            'message': 'Board published successfully!'
        })
    except Exception as e:
        import traceback
        return JsonResponse({'error': str(e), 'trace': traceback.format_exc()}, status=400)


# ✅ VIEW BOARD (Shareable URL - Member Only, NOT for Admins)
@login_required
def view_board(request, share_token):
    """View published board - accessible to board members and board admin"""
    board = get_object_or_404(Board, share_token=share_token, is_published=True)
    
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Allow if:
    # 1. User is the board admin (owner)
    # 2. User is a board member
    is_board_admin = board.admin == request.user
    is_board_member = BoardMember.objects.filter(user=request.user, board=board).exists()
    
    if not (is_board_admin or is_board_member):
        return render(request, 'board_access_denied.html', {
            'message': 'You do not have access to this board. Please contact the admin to be added as a member.'
        })
    
    canvas_data = board.canvas_data if board.canvas_data else {'elements': []}
    return render(request, 'view_board.html', {
        'board': board,
        'canvas_data': json.dumps(canvas_data),
        'is_board_admin': is_board_admin,
    })
    
# ✅ LOGOUT
@login_required
def logout_view(request):
    if 'is_admin' in request.session:
        del request.session['is_admin']
    logout(request)
    return redirect('login')


# ✅ HOME (Admin redirects to manage, Member to view boards)
@login_required
def home(request):
    """Route authenticated users to appropriate dashboard based on role."""
    if not request.user.is_authenticated:
        return redirect('login')
    
    # Check if user is admin
    is_admin = BoardMember.objects.filter(user=request.user, role='admin').exists()
    
    if is_admin:
        # Admins land on Manage Communities (new hierarchy)
        return redirect('manage_communities')
    else:
        # Members land on board list
        return redirect('view_board_list')


# ✅ VIEW BOARD LIST (Member - Shows accessible boards)
@login_required
def view_board_list(request):
    """Member view - shows all boards they have access to (via community membership)"""
    # Get all communities where user is a member
    user_communities = BoardMember.objects.filter(user=request.user).values_list('community_id', flat=True)
    
    # Get all published boards from those communities
    boards = Board.objects.filter(community_id__in=user_communities, is_published=True).order_by('-published_at')

    # Handle search query
    search_query = request.GET.get('q', '')
    if search_query:
        boards = boards.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    return render(request, 'view_board_list.html', {
        'boards': boards,
        'search_query': search_query,
    })

# ✅ CREATE BOARD
@login_required
def create_board(request):
    if request.method == 'POST':
        form = BoardForm(request.POST)
        if form.is_valid():
            board = form.save(commit=False)
            board.admin = request.user
            board.save()
            # Attach board to a community via BoardMember. Use board.community if provided,
            # otherwise pick an admin-owned community or create a default one.
            community_for_member = getattr(board, 'community', None)
            if not community_for_member:
                community_for_member = Community.objects.filter(admin=request.user).first() or Community.objects.first()
                if not community_for_member:
                    community_for_member = Community.objects.create(name=f"{request.user.username} Community", description="Auto-created community", admin=request.user)

            # Use get_or_create to avoid duplicate user+community constraint
            BoardMember.objects.get_or_create(
                user=request.user,
                community=community_for_member,
                defaults={'board': board, 'role': 'admin'}
            )
            return redirect('board_detail', board_id=board.id)
    else:
        form = BoardForm()
    return render(request, 'create_board.html', {'form': form})

# ✅ BOARD DETAIL
@login_required
@board_member_required
def board_detail(request, board_id):
    board = get_object_or_404(Board, id=board_id)
    
    # Allow access if:
    # 1. User is the board admin (owner)
    # 2. User is a community member (at any level - board or community)
    # 3. Board is not attached to a community (legacy boards)
    
    if board.community:
        # Board is part of a community
        if request.user.is_authenticated:
            is_board_admin = board.admin == request.user
            is_community_member = BoardMember.objects.filter(
                user=request.user, 
                community=board.community
            ).exists()
            
            # Allow if user is board admin OR community member
            if not (is_board_admin or is_community_member):
                return render(request, 'board_access_denied.html', {'board': board})
        else:
            # Redirect to login if user is not authenticated
            return redirect('login')
    
    comments = Comment.objects.filter(board=board).order_by('-created_at')
    likes = Like.objects.filter(board=board)
    
    context = {
        'board': board,
        'comments': comments,
        'likes': likes,
        'is_board_admin': board.admin == request.user if request.user.is_authenticated else False,
    }
    return render(request, 'board_detail.html', context)

# ✅ ADD COMMENT TO BOARD
@login_required
@board_member_required
def add_comment_to_board(request, board_id):
    board = get_object_or_404(Board, id=board_id)
    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            Comment.objects.create(board=board, author=request.user, content=content)
    return redirect('board_detail', board_id=board.id)

# ✅ TOGGLE LIKE ON BOARD
@login_required
@require_http_methods(["POST"])
@board_member_required
def toggle_like_on_board(request, board_id):
    board = get_object_or_404(Board, id=board_id)
    like, created = Like.objects.get_or_create(board=board, user=request.user)

    if not created:
        like.delete()
        liked = False
    else:
        liked = True

    return JsonResponse({
        'liked': liked,
        'like_count': board.likes.count()
    })


# ✅ COMMUNITY MANAGEMENT VIEWS

@login_required
def manage_communities(request):
    """Admin view to manage all their communities"""
    from .models import Community
    # Get all communities where user is admin
    admin_communities = Community.objects.filter(admin=request.user).order_by('-created_at')

    # Handle search query
    search_query = request.GET.get('q', '')
    if search_query:
        admin_communities = admin_communities.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )

    # Get stats for each community
    for community in admin_communities:
        community.boards_count = community.boards.count()
        community.members_count = BoardMember.objects.filter(community=community).count()

    return render(request, 'manage_communities.html', {
        'communities': admin_communities,
        'search_query': search_query,
    })


@login_required
def create_community(request):
    """Admin creates a new community"""
    # Allow Django staff/superusers or BoardMember admins to create communities
    if not (getattr(request.user, 'is_staff', False) or BoardMember.objects.filter(user=request.user, role='admin').exists()):
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('home')

    if request.method == 'POST':
        form = CommunityForm(request.POST)
        if form.is_valid():
            community = form.save(commit=False)
            community.admin = request.user
            community.save()
            # Add admin as member with board=None and restriction (use get_or_create to be safe)
            BoardMember.objects.get_or_create(
                user=request.user,
                community=community,
                defaults={
                    'board': None,
                    'role': 'admin',
                    'restriction': 'full_access'
                }
            )
            messages.success(request, f'Community "{community.name}" created successfully!')
            return redirect('community_detail', community_id=community.id)
    else:
        form = CommunityForm()

    return render(request, 'create_community.html', {'form': form})


@login_required
def community_detail(request, community_id):
    """View community details and manage boards/members"""
    from .models import Community
    from django.db.models import Q
    community = get_object_or_404(Community, id=community_id)

    # Check if user is admin of this community (allow community.admin or a BoardMember admin record)
    if not (community.admin == request.user or BoardMember.objects.filter(user=request.user, community=community, role='admin').exists()):
        messages.error(request, 'You do not have permission to access this community.')
        return redirect('home')

    boards = community.boards.all().order_by('-created_at')
    # Collect all user ids that are relevant to this community:
    # - community-scoped BoardMember rows
    # - board-scoped BoardMember rows (boards that belong to this community)
    # - users who liked or commented on boards in this community
    # - board admins for boards in this community
    from types import SimpleNamespace
    user_ids = set()
    user_ids.update(BoardMember.objects.filter(community=community).values_list('user_id', flat=True))
    user_ids.update(BoardMember.objects.filter(board__community=community).values_list('user_id', flat=True))
    user_ids.update(Like.objects.filter(board__community=community).values_list('user_id', flat=True))
    user_ids.update(Comment.objects.filter(board__community=community).values_list('author_id', flat=True))
    user_ids.update(Board.objects.filter(community=community).values_list('admin_id', flat=True))

    # Build a members_list where each item is either a real BoardMember
    # instance (if one exists for this community) or a lightweight object
    # containing the user and default role/restriction so the admin can
    # see and add/remove them.
    members_list = []
    for uid in sorted(u for u in user_ids if u):
        user = User.objects.filter(id=uid).first()
        if not user:
            continue
        bm = BoardMember.objects.filter(user=user, community=community).first()
        if not bm:
            bm = BoardMember.objects.filter(user=user, board__community=community).order_by('-joined_at').first()
        if bm:
            members_list.append(bm)
        else:
            members_list.append(SimpleNamespace(user=user, role='member', restriction='full_access', id=None))

    context = {
        'community': community,
        'boards': boards,
        'members': members_list,
        'members_count': len(members_list),
    }
    return render(request, 'community_detail.html', context)


@login_required
def add_community_member(request, community_id):
    """Admin adds a member to community"""
    from .models import Community
    from .forms import AddMemberForm

    community = get_object_or_404(Community, id=community_id)

    # Check if user is admin of this community
    if community.admin != request.user:
        messages.error(request, 'You do not have permission to access this community.')
        return redirect('home')

    if request.method == 'POST':
        form = AddMemberForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            role = form.cleaned_data['role']
            restriction = form.cleaned_data['restriction']

            member, created = BoardMember.objects.get_or_create(
                user=user,
                community=community,
                defaults={'role': role, 'restriction': restriction, 'board': None}
            )
            if created:
                messages.success(request, f'User "{user.username}" added to community successfully!')
            else:
                messages.warning(request, f'User "{user.username}" is already a member of this community.')
            return redirect('community_detail', community_id=community.id)
    else:
        form = AddMemberForm()

    context = {
        'community': community,
        'form': form,
    }
    return render(request, 'add_community_member.html', context)


@login_required
def remove_community_member(request, community_id, member_id):
    """Admin removes a member from community"""
    from .models import Community
    community = get_object_or_404(Community, id=community_id)

    # Check if user is admin of this community (allow community.admin)
    if not (community.admin == request.user or BoardMember.objects.filter(user=request.user, community=community, role='admin').exists()):
        messages.error(request, 'You do not have permission to access this community.')
        return redirect('home')

    member = get_object_or_404(BoardMember, id=member_id, community=community)

    if member.role == 'admin' and community.admin == member.user:
        messages.error(request, 'You cannot remove the community admin.')
        return redirect('community_detail', community_id=community.id)

    member_username = member.user.username
    member.delete()
    messages.success(request, f'User "{member_username}" removed from community.')
    return redirect('community_detail', community_id=community.id)


@login_required
def update_member_restriction(request, community_id, member_id):
    """Admin updates a member's restriction level"""
    from .models import Community
    community = get_object_or_404(Community, id=community_id)

    # Check if user is admin of this community (allow community.admin)
    if not (community.admin == request.user or BoardMember.objects.filter(user=request.user, community=community, role='admin').exists()):
        messages.error(request, 'You do not have permission to access this community.')
        return redirect('home')

    member = get_object_or_404(BoardMember, id=member_id, community=community)

    if request.method == 'POST':
        restriction = request.POST.get('restriction')
        if restriction in dict(member._meta.get_field('restriction').choices):
            member.restriction = restriction
            member.save()
            messages.success(request, f'Restriction updated for {member.user.username}.')
        else:
            messages.error(request, 'Invalid restriction.')

    return redirect('community_detail', community_id=community.id)


@login_required
def delete_community(request, community_id):
    """Admin deletes a community"""
    from .models import Community
    community = get_object_or_404(Community, id=community_id)

    # Check if user is admin of this community
    if community.admin != request.user:
        messages.error(request, 'You do not have permission to delete this community.')
        return redirect('home')

    if request.method == 'POST':
        community_name = community.name
        community.delete()
        messages.success(request, f'Community "{community_name}" has been deleted successfully.')
        return redirect('manage_communities')

    return redirect('manage_communities')


# --- MEMBER COMMUNITY VIEWS ---
from django.db.models import Count

@login_required
def member_communities(request):
    """Show communities the user is a member of."""
    # Collect community ids from community-scoped and board-scoped memberships
    community_ids = set()
    community_ids.update(BoardMember.objects.filter(user=request.user, community__isnull=False).values_list('community_id', flat=True))
    community_ids.update(BoardMember.objects.filter(user=request.user, board__community__isnull=False).values_list('board__community_id', flat=True))
    community_ids = [cid for cid in community_ids if cid]
    communities = Community.objects.filter(id__in=community_ids)
    return render(request, 'member_communities.html', {'communities': communities})

@login_required
def community_discovery(request):
    """Show all communities, allow user to send join requests."""
    from django.db.models import Q
    
    # Get communities user is already a member of (at any level)
    user_community_ids = set()
    user_community_ids.update(BoardMember.objects.filter(user=request.user, community__isnull=False).values_list('community_id', flat=True))
    user_community_ids.update(BoardMember.objects.filter(user=request.user, board__community__isnull=False).values_list('board__community_id', flat=True))
    user_community_ids = [cid for cid in user_community_ids if cid]
    
    # Show communities user is NOT a member of, with member count
    communities = Community.objects.annotate(
        member_count=Count('boardmember', distinct=True)
    ).exclude(id__in=user_community_ids)
    
    # Handle join request
    if request.method == 'POST':
        community_id = request.POST.get('community_id')
        community = Community.objects.filter(id=community_id).first()
        if community:
            # Check if user is already a member
            existing = BoardMember.objects.filter(user=request.user, community=community).exists()
            if not existing:
                BoardMember.objects.create(user=request.user, community=community, role='member', board=None)
                messages.success(request, f'Successfully joined {community.name}!')
            else:
                messages.info(request, f'You are already a member of {community.name}.')
            return redirect('member_communities')
    
    return render(request, 'community_discovery.html', {'communities': communities})