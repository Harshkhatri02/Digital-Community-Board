# Community Board

A modern, full-featured Django-based web application for managing community boards with hierarchical organization. Administrators can create and manage communities, add members with specific restrictions, and publish boards within those communities. Members can view, comment, and interact with boards according to their assigned permission levels.

## Project Overview

The Community Board is a multi-user platform designed to facilitate organized discussion and collaboration within communities. The system features a clear hierarchy: **Communities → Boards → Members & Interactions**. Admins manage the entire community structure and member permissions, while members interact with boards based on their assigned restriction levels.

### User Roles & Permissions

- **Admin:** Full control over community creation, board management, member management, and viewing detailed analytics and interactions
- **Moderator:** Can assist with community moderation and member management (extensible role)
- **Member:** Can view, comment on, and like boards according to assigned restriction levels

## Key Features

### 1. Community Management
- **Create Communities:** Admins can create and manage multiple communities
- **Community Details Dashboard:** View all boards and members within a community
- **Community Search:** Search communities by name or description

### 2. Board Management
- **Create & Edit Boards:** Admins can create boards within communities with descriptions
- **Canvas-Based Board Builder:** Visual editor for designing interactive board layouts
- **Publish & Share:** Generate unique share tokens for published boards with shareable links
- **Draft Management:** Save boards as drafts before publishing
- **Delete Boards:** Remove boards when no longer needed

### 3. Member Management
- **Add Members to Communities:** Admins can invite users to join communities
- **Role Assignment:** Assign specific roles (Member, Moderator) to community members
- **Restriction Levels:** Control what members can do with three granular permission tiers:
  - **Read Only:** Members can only view boards
  - **View & Comment:** Members can view and comment on boards
  - **Full Access:** Members can like, comment, and fully interact with boards
- **Remove Members:** Admins can remove members from communities

### 4. Board Interactions & Analytics
- **Comments System:** Members can leave detailed comments on boards
- **Like/Unlike System:** Members can express appreciation for boards
- **Engagement Analytics:** Admins can view:
  - Total likes and comments per board
  - User interaction history with timestamps
  - Engagement rate calculations
  - User-specific interaction data

### 5. Enhanced User Interface
- **Modern Responsive Design:** Built with Tailwind CSS for a professional look
- **Gradient Navigation Bar:** Sticky header with quick access to key features
- **Card-Based Layouts:** Organized content with visual hierarchy
- **Interactive Dashboard:** Real-time statistics and metrics
- **Search & Filter:** Find boards and communities easily
- **Font Awesome Icons:** Professional iconography throughout

### 6. Authentication & Security
- **User Registration:** Secure account creation with password validation
- **Admin Code Protection:** Special code required for admin registration
- **Session Management:** Secure session handling and CSRF protection
- **Role-Based Access Control:** Automatic redirection based on user roles
- **Login Persistence:** Users remain logged in across sessions

### 7. Technical Features
- **Django ORM:** Efficient database queries and relationships
- **SQLite Database:** Lightweight, serverless database ideal for development
- **JSON Field Support:** Canvas data stored as JSON for flexibility
- **Pagination & Search:** Handle large datasets efficiently
- **Error Handling:** Comprehensive error messages and user feedback
- **Admin Dashboard:** Built-in Django admin interface for system management

## Project Structure

```
communityboard/
├── board/                          # Main Django app
│   ├── migrations/                 # Database migrations
│   │   ├── 0001_initial.py
│   │   ├── 0002_add_restrictions.py
│   │   └── 0003_alter_boardmember_board.py
│   ├── static/
│   │   ├── admin/                  # Django admin static files
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── main.js
│   ├── templates/                  # HTML templates
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── base.html               # Base template with navbar
│   │   ├── home.html
│   │   ├── about.html
│   │   ├── contact.html
│   │   ├── manage_boards.html      # Admin board management
│   │   ├── manage_communities.html # Admin community management
│   │   ├── create_community.html   # Create community form
│   │   ├── community_detail.html   # Community dashboard
│   │   ├── add_community_member.html # Add member form
│   │   ├── create_board.html
│   │   ├── canvas_board.html       # Board builder
│   │   ├── edit_board.html
│   │   ├── board_detail.html       # Board with analytics
│   │   ├── view_board.html         # Member board view
│   │   ├── view_board_list.html    # Member board listing
│   │   └── board_access_denied.html
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py                    # Django forms for models
│   ├── models.py                   # Database models
│   ├── urls.py                     # URL routing
│   ├── utils.py                    # Utility functions & decorators
│   ├── views.py                    # View logic
│   └── tests.py
├── communityboard/                 # Django project settings
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py                 # Project configuration
│   ├── urls.py                     # Project-level URL config
│   └── wsgi.py
├── db.sqlite3                       # SQLite database
├── manage.py                        # Django management utility
├── requirements.txt                 # Python dependencies
└── README.md                        # This file
```

## Database Models

### Community
- `name` (CharField): Unique community name
- `description` (TextField): Community description
- `admin` (ForeignKey → User): Community administrator
- `created_at` (DateTimeField): Creation timestamp

### Board
- `community` (ForeignKey → Community): Parent community
- `name` (CharField): Board name
- `description` (TextField): Board description
- `admin` (ForeignKey → User): Board creator/admin
- `is_private` (BooleanField): Privacy flag
- `is_published` (BooleanField): Publication status
- `share_token` (CharField): Unique shareable link token
- `canvas_data` (JSONField): Visual layout data
- `created_at` (DateTimeField): Creation timestamp
- `published_at` (DateTimeField): Publication timestamp

### BoardMember
- `user` (ForeignKey → User): Member user account
- `community` (ForeignKey → Community): Community membership
- `board` (ForeignKey → Board): Optional board membership
- `role` (CharField): Role choice (admin, moderator, member)
- `restriction` (CharField): Permission level (read_only, comment_only, full_access)
- `joined_at` (DateTimeField): Join timestamp

### Like
- `board` (ForeignKey → Board): Liked board
- `user` (ForeignKey → User): User who liked
- `created_at` (DateTimeField): Like timestamp

### Comment
- `board` (ForeignKey → Board): Board commented on
- `author` (ForeignKey → User): Comment author
- `content` (TextField): Comment text
- `created_at` (DateTimeField): Comment timestamp

## Dependencies

### Core Framework
- **Django 5.2** - Web framework
- **Pillow 10.1.0** - Image processing library

### Frontend
- **Tailwind CSS** - Utility-first CSS framework (via CDN)
- **Font Awesome 6.4.0** - Icon library (via CDN)

### Database
- **SQLite3** - Bundled with Python

## Installation & Setup

### 1. Prerequisites
- Python 3.8+
- pip (Python package manager)
- Git

### 2. Clone the Repository
```bash
git clone <repository-url>
cd mca-sem-1-project/communityboard
```

### 3. Create Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Apply Database Migrations
```bash
python manage.py migrate
```

### 6. Run Development Server
```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## Usage Guide

### For Administrators

1. **Register as Admin**
   - Go to `/register/`
   - Select "Publisher/Admin" role
   - Enter admin code: `ADMINSECRET2024`

2. **Create a Community**
   - Navigate to "Manage Communities"
   - Click "Create New Community"
   - Enter community name and description
   - You are automatically added as admin

3. **Manage Community**
   - View community details and all boards
   - View all community members
   - Add new members with specific roles and restrictions
   - Remove members as needed

4. **Create Boards**
   - Within a community, click "Create Board"
   - Use the canvas editor to design the board layout
   - Add text, shapes, and other elements
   - Publish board to generate shareable link

5. **View Analytics**
   - Access board details to see:
     - Number of likes and comments
     - User interaction history
     - Engagement analytics

### For Members

1. **Register as Member**
   - Go to `/register/`
   - Select "User/Viewer" role
   - Complete registration

2. **View Boards**
   - Navigate to "View Boards"
   - Browse accessible boards in communities you joined
   - Search for specific boards

3. **Interact with Boards**
   - Depending on your restriction level:
     - **Read Only:** View board content only
     - **View & Comment:** View and add comments
     - **Full Access:** Like, comment, and fully interact

## API Endpoints

### Authentication
- `POST /register/` - User registration
- `POST /login/` - User login
- `GET /logout/` - User logout

### Communities
- `GET /communities/` - List user's communities (admin)
- `GET /community/create/` - Create community form
- `POST /community/create/` - Submit new community
- `GET /community/<id>/` - View community details
- `POST /community/<id>/delete/` - Delete community
- `GET /community/<id>/add-member/` - Add member form
- `POST /community/<id>/add-member/` - Add member to community
- `GET /community/<id>/member/<id>/remove/` - Remove member
- `POST /community/<id>/member/<id>/restriction/` - Update restriction level

### Boards
- `GET /board/manage/` - List admin's boards
- `GET /board/view/` - List member's accessible boards
- `GET /canvas/` - Create new board (canvas editor)
- `POST /boards/create/` - Submit new board
- `GET /board/<id>/edit/` - Edit board
- `POST /board/publish/` - Publish board
- `GET /board/view/<token>/` - View published board (member)
- `GET /board/<id>/` - Board details with analytics
- `POST /board/<id>/delete/` - Delete board

### Interactions
- `POST /board/<id>/comment/` - Add comment
- `POST /board/<id>/like/` - Toggle like

## Features Implemented

✅ User authentication with role-based access control
✅ Community creation and management
✅ Hierarchical board organization within communities
✅ Member management with granular restrictions
✅ Interactive board canvas builder
✅ Publish and share boards with unique tokens
✅ Comments and likes system
✅ Detailed engagement analytics for admins
✅ Modern responsive UI with Tailwind CSS
✅ Search functionality
✅ Admin dashboard
✅ Session management
✅ CSRF protection
✅ Auto-login redirection for authenticated users
✅ Role-based navigation and access control

## Future Enhancements

- Real-time notifications for new comments and likes
- File attachment support for boards and comments
- Board templates for quick creation
- Advanced analytics and reporting
- Community invitations via email
- Rich text editor for board descriptions
- Board versioning and history
- Bulk member import from CSV
- Custom permission levels
- Mobile app development
- API authentication with tokens
- WebSocket support for real-time updates

## Security Considerations

- Passwords are hashed using Django's default password hasher
- CSRF tokens protect against cross-site attacks
- SQL injection prevention through ORM
- XSS protection via template escaping
- Admin code required for admin registration
- Session-based authentication
- Login required decorators on protected views
- Permission checking on all restricted endpoints

## Troubleshooting

### Port Already in Use
```bash
python manage.py runserver 8001
```

### Database Errors
```bash
python manage.py migrate --run-syncdb
```

### Template Not Found
Ensure `TEMPLATES` setting in `settings.py` points to correct directory

### Static Files Not Loading
```bash
python manage.py collectstatic
```

### Fresh Database Setup
```bash
rm db.sqlite3
python manage.py migrate
```

## Development Workflow

1. **Create Virtual Environment:** Isolate project dependencies
2. **Activate Virtual Environment:** Use project-specific Python packages
3. **Run Migrations:** Apply database schema changes
4. **Start Development Server:** Begin local development
5. **Test Changes:** Verify functionality in browser
6. **Commit Changes:** Use version control for tracking

## Performance Considerations

- Database queries are optimized with select_related and prefetch_related
- Static files are served efficiently through Django's development server
- CSS and JavaScript are minified in production deployment
- Database indexes on frequently queried fields
- Pagination implemented for large datasets

## Support & Contact

For issues, feature requests, or questions, please contact the development team or open an issue in the repository.

## License

This project is open-source and available for educational and commercial use.

## Contributors

- Development Team - MCA Semester 1 Project

---

**Last Updated:** November 2024
**Version:** 2.0 (Community-based restructure with hierarchical access control and restrictions)
**Status:** Production Ready
