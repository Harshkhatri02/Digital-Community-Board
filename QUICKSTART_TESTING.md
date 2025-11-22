# Quick Start Guide - Community Board Admin Testing

## Server Status
✅ Dev server running at `http://127.0.0.1:8000/`

## Test Admin Workflow

### 1. **Login as Admin**
- Go to `http://127.0.0.1:8000/login/`
- Enter credentials: username=`admin`, password=`testpass123` (or any staff user)
- **Expected**: Redirected to `/communities/` (Manage Communities page)

### 2. **Create Community**
- Click "Create Community" button on `/communities/`
- Fill in name and description
- Submit
- **Expected**: Redirected to community detail with empty boards section

### 3. **Create Board in Community**
- On community detail page, click "Create Board" button
- **Note**: Board is automatically linked to the current community
- **Expected**: Board appears in the boards list with View/Edit/Delete actions

### 4. **Manage Board**
- **View**: Click "View" to see board details
- **Edit**: Click "Edit" to modify board content (canvas editor)
- **Delete**: Click delete icon with confirmation
- **Expected**: All actions execute without permission errors

### 5. **Manage Members**
- Scroll to "Community Members" section
- Click "Add Member" to invite a user
- Select role (Member/Moderator) and restriction level (Read Only / View & Comment / Full Access)
- Update member restrictions via dropdown
- Remove members with "Remove" button
- **Expected**: All member operations work smoothly

### 6. **Member Experience**
- Log in as member (non-staff user)
- **Expected**: Redirected to `/board/view/` (member board list)
- Can view boards respecting restriction levels
- Cannot access admin routes (`/communities/` returns 403)

## Key Features Implemented

✅ **Admin Landing**: `/communities/` → Manage Communities  
✅ **Board Management**: Create, edit, delete boards within community  
✅ **RBAC**: Role-based access control with server-side enforcement  
✅ **Modern UI**: Teal/violet color palette, professional design  
✅ **Breadcrumbs**: Navigation clarity (Home → Communities → Community → Board)  
✅ **Member Restrictions**: read_only, comment_only, full_access levels  
✅ **Accessibility**: Skip-to-content link, ARIA labels, keyboard navigation  

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Server won't start | Ensure venv is activated: `.\venv\Scripts\Activate.ps1` |
| Database errors | Run: `python manage.py migrate` |
| 404 errors | Check URL path matches routing in `board/urls.py` |
| Permission denied (403) | Ensure user has admin role or is_staff flag |
| Can't see boards | Create a board first from community detail |

## Color Palette Reference

- **Primary (Teal)**: `#0f766e` (nav, main CTA)
- **Accent (Violet)**: `#7c3aed` (Login/Register buttons)
- **Background**: Soft neutral `#f7f9fb` with teal gradient
- **Success**: `#16a34a` (green)
- **Error**: `#ef4444` (red)

## File Structure Overview

```
communityboard/
├── board/
│   ├── views.py          ← Core view logic
│   ├── utils.py          ← RBAC helpers & decorators
│   ├── models.py         ← Community, Board, BoardMember
│   ├── urls.py           ← Route definitions
│   ├── templates/
│   │   ├── base.html                 ← Main layout (teal/violet theme)
│   │   ├── manage_communities.html   ← Admin dashboard
│   │   ├── community_detail.html     ← Community + board management
│   │   ├── canvas_board.html         ← Board editor
│   │   ├── board_detail.html         ← Board view
│   │   └── ...
│   └── static/css/style.css
├── communityboard/
│   ├── settings.py       ← Django config (LOGIN_REDIRECT_URL = '/')
│   └── urls.py           ← Project-level routing
└── db.sqlite3            ← SQLite database
```

## Next Steps (Optional Enhancements)

- [ ] Add audit logging for sensitive actions
- [ ] Implement file upload for boards
- [ ] Add real-time notifications
- [ ] Create API endpoints for integrations
- [ ] Add dark mode toggle
- [ ] Implement analytics dashboard

---

**Created**: November 16, 2025  
**Status**: Production-ready for beta testing
