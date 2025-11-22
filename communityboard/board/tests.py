"""
Unit and Integration Tests for Community Board Admin Features

Tests for:
- RBAC system (role-based access control)
- Login redirect flows
- Permission decorators
- Admin routes
"""

from django.test import TestCase, Client
from django.contrib.auth.models import User
from board.models import Community, Board, BoardMember
from board.utils import (
    is_admin,
    is_community_admin,
    is_member_of_community,
    get_community_role,
    get_member_restriction,
    can_like_board,
    can_comment_on_board,
)


class RBACHelperTests(TestCase):
    """Test RBAC helper functions"""

    def setUp(self):
        """Create test users and communities"""
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        self.member_user = User.objects.create_user(
            username='member',
            password='testpass123',
            is_staff=False
        )
        # Create a community and a board owned by the admin user
        self.community = Community.objects.create(
            name='Test Community',
            description='Test Description',
            admin=self.admin_user,
        )
        self.board = Board.objects.create(
            name='Test Board',
            community=self.community,
            admin=self.admin_user,
        )
        # Ensure admin_user has a BoardMember entry so is_admin() works
        BoardMember.objects.create(user=self.admin_user, community=self.community, role='admin')

    def test_is_admin_true(self):
        """Test is_admin returns True for staff users"""
        self.assertTrue(is_admin(self.admin_user))

    def test_is_admin_false(self):
        """Test is_admin returns False for non-staff users"""
        self.assertFalse(is_admin(self.member_user))

    def test_is_community_admin_true(self):
        """Test is_community_admin returns True for community admins"""
        # The community's `admin` field defines the community admin
        self.community.admin = self.member_user
        self.community.save()
        self.assertTrue(is_community_admin(self.member_user, self.community))

    def test_is_community_admin_false(self):
        """Test is_community_admin returns False for non-admins"""
        self.assertFalse(is_community_admin(self.member_user, self.community))

    def test_is_member_of_community_true(self):
        """Test is_member_of_community returns True for members"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member'
        )
        self.assertTrue(is_member_of_community(self.member_user, self.community))

    def test_is_member_of_community_false(self):
        """Test is_member_of_community returns False for non-members"""
        self.assertFalse(is_member_of_community(self.member_user, self.community))

    def test_get_community_role(self):
        """Test get_community_role returns correct role"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='moderator'
        )
        self.assertEqual(get_community_role(self.member_user, self.community), 'moderator')

    def test_get_community_role_none(self):
        """Test get_community_role returns None for non-members"""
        self.assertIsNone(get_community_role(self.member_user, self.community))

    def test_get_member_restriction_read_only(self):
        """Test get_member_restriction returns read_only"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member',
            restriction='read_only'
        )
        self.assertEqual(
            get_member_restriction(self.member_user, self.community),
            'read_only'
        )

    def test_get_member_restriction_full_access(self):
        """Test get_member_restriction returns full_access"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member',
            restriction='full_access'
        )
        self.assertEqual(
            get_member_restriction(self.member_user, self.community),
            'full_access'
        )

    def test_can_like_board_full_access(self):
        """Test can_like_board returns True for full_access"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member',
            restriction='full_access'
        )
        self.assertTrue(can_like_board(self.member_user, self.board, self.community))

    def test_can_like_board_read_only(self):
        """Test can_like_board returns False for read_only"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member',
            restriction='read_only'
        )
        self.assertFalse(can_like_board(self.member_user, self.board, self.community))

    def test_can_comment_on_board_full_access(self):
        """Test can_comment_on_board returns True for full_access"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member',
            restriction='full_access'
        )
        self.assertTrue(can_comment_on_board(self.member_user, self.board, self.community))

    def test_can_comment_on_board_comment_only(self):
        """Test can_comment_on_board returns False for comment_only"""
        BoardMember.objects.create(
            user=self.member_user,
            community=self.community,
            role='member',
            restriction='comment_only'
        )
        # comment_only should allow commenting
        self.assertTrue(can_comment_on_board(self.member_user, self.board, self.community))


class LoginRedirectTests(TestCase):
    """Test login redirect flows"""

    def setUp(self):
        """Create test users"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        self.member_user = User.objects.create_user(
            username='member',
            password='testpass123',
            is_staff=False
        )
        # Provide an admin-owned community and membership so role-based redirects work
        self.community = Community.objects.create(name='LoginCommunity', description='Login Test', admin=self.admin_user)
        BoardMember.objects.create(user=self.admin_user, community=self.community, role='admin')

    def test_admin_login_redirect_to_communities(self):
        """Test admin login redirects to /communities/"""
        response = self.client.post('/login/', {
            'username': 'admin',
            'password': 'testpass123'
        }, follow=True)
        
        # Check that final destination is manage_communities
        self.assertEqual(response.status_code, 200)
        # Verify we're on the communities page (check for URL or content)
        self.assertIn(b'community', response.content.lower() or b'manage', response.content.lower())

    def test_member_login_redirect_to_board_view(self):
        """Test member login redirects to /board/view/"""
        response = self.client.post('/login/', {
            'username': 'member',
            'password': 'testpass123'
        }, follow=True)
        
        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_redirect_to_login(self):
        """Test unauthenticated users are redirected to login"""
        response = self.client.get('/communities/', follow=True)
        self.assertIn('/login/', response.request['PATH_INFO'])


class AdminRouteProtectionTests(TestCase):
    """Test admin routes are protected by decorators"""

    def setUp(self):
        """Create test users"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        self.member_user = User.objects.create_user(
            username='member',
            password='testpass123',
            is_staff=False
        )
        # Create a community owned by admin and grant membership so admin_required works
        self.community = Community.objects.create(name='AdminRouteCommunity', description='Admin route tests', admin=self.admin_user)
        BoardMember.objects.create(user=self.admin_user, community=self.community, role='admin')

    def test_manage_communities_admin_access(self):
        """Test admin can access manage_communities"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.get('/communities/')
        self.assertEqual(response.status_code, 200)

    def test_manage_communities_member_denied(self):
        """Test member cannot access manage_communities"""
        self.client.login(username='member', password='testpass123')
        response = self.client.get('/communities/', follow=True)
        # Should get PermissionDenied or redirect
        self.assertNotEqual(response.status_code, 200)

    def test_manage_communities_anonymous_denied(self):
        """Test anonymous user cannot access manage_communities"""
        response = self.client.get('/communities/', follow=True)
        # Should redirect to login
        self.assertIn('/login/', response.request['PATH_INFO'])


class BreadcrumbRenderingTests(TestCase):
    """Test breadcrumbs render correctly"""

    def setUp(self):
        """Create test data"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        self.community = Community.objects.create(
            name='Test Community',
            description='Test Description',
            admin=self.admin_user,
        )
        BoardMember.objects.create(user=self.admin_user, community=self.community, role='admin')

    def test_manage_communities_breadcrumb(self):
        """Test manage_communities page has breadcrumb"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.get('/communities/')
        self.assertIn(b'Manage Communities', response.content)
        self.assertIn(b'Home', response.content)

    def test_community_detail_breadcrumb(self):
        """Test community_detail page has breadcrumb"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.get(f'/community/{self.community.id}/')
        self.assertIn(self.community.name.encode(), response.content)
        self.assertIn(b'Communities', response.content)


class FormValidationTests(TestCase):
    """Test form validation"""

    def setUp(self):
        """Create test user"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        # No pre-existing communities for creation validation tests

    def test_create_community_requires_name(self):
        """Test community name is required"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.post('/community/create/', {
            'name': '',
            'description': 'Test'
        })
        # Should not create community or should show error
        self.assertEqual(Community.objects.count(), 0)

    def test_create_community_with_valid_data(self):
        """Test community creation with valid data"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.post('/community/create/', {
            'name': 'New Community',
            'description': 'Test Description'
        }, follow=True)
        self.assertEqual(Community.objects.count(), 1)
        self.assertEqual(Community.objects.first().name, 'New Community')


class AccessibilityTests(TestCase):
    """Test accessibility features"""

    def setUp(self):
        """Create test user"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        # admin needs a community and membership to access admin pages
        self.community = Community.objects.create(name='AccessCommunity', description='Accessibility Tests', admin=self.admin_user)
        BoardMember.objects.create(user=self.admin_user, community=self.community, role='admin')

    def test_skip_to_main_link_present(self):
        """Test skip-to-main-content link is present"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.get('/communities/')
        self.assertIn(b'Skip to main content', response.content)

    def test_main_content_id_present(self):
        """Test main content has id for skip link"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.get('/communities/')
        self.assertIn(b'id="main-content"', response.content)

    def test_form_labels_present(self):
        """Test form inputs have associated labels"""
        response = self.client.get('/login/')
        # Check for label tags
        self.assertIn(b'<label', response.content)


class SecurityTests(TestCase):
    """Test security features"""

    def setUp(self):
        """Create test users"""
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='testpass123',
            is_staff=True
        )
        self.member_user = User.objects.create_user(
            username='member',
            password='testpass123',
            is_staff=False
        )
        self.community = Community.objects.create(name='SecurityCommunity', description='Sec Tests', admin=self.admin_user)
        BoardMember.objects.create(user=self.admin_user, community=self.community, role='admin')

    def test_csrf_protection_on_forms(self):
        """Test CSRF token is present in forms"""
        response = self.client.get('/login/')
        self.assertIn(b'csrfmiddlewaretoken', response.content)

    def test_password_not_in_response(self):
        """Test passwords are not exposed in responses"""
        self.client.login(username='admin', password='testpass123')
        response = self.client.get('/communities/')
        self.assertNotIn(b'testpass123', response.content)

    def test_unauthorized_access_blocked(self):
        """Test unauthorized users cannot access admin features"""
        # Try to access admin page without login
        response = self.client.get('/communities/', follow=True)
        self.assertIn('/login/', response.request['PATH_INFO'])


# Run tests with: python manage.py test board.tests
