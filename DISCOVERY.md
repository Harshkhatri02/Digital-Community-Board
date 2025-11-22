# Discovery Report: Community Board Admin UX Fix

## Executive Summary

**Critical Issue Found:** After admin login, users are redirected to home (`/`) which then redirects to `manage_boards` (`/board/manage/`). **Correct behavior:** Admins should land directly on **Manage Communities** (`/communities/`).

**Root Cause:** Multi-layer redirect chain with misaligned role logic.

---

## Detected Stack & Architecture

### Technology Stack
- **Framework:** Django 5.2.7
- **Database:** SQLite3
- **Frontend:** Tailwind CSS (CDN), Font Awesome 6.4.0 (CDN)
- **Auth:** Django built-in auth with session-based login
- **Python Version:** 3.11+ (inferred from project structure)

### Key Apps & Folders
```
communityboard/
├── communityboard/         # Project settings and root URL config
│   ├── settings.py         # Django settings (LOGIN_REDIRECT_URL issues here)
│   └── urls.py             # Project-level routing
├── board/                  # Main app with all models, views, forms, templates
│   ├── models.py           # 5 models: Community, Board, BoardMember, Like, Comment
│   ├── views.py            # 537 lines, 20+ views (login, register, manage_*, create_*, detail views)
│   ├── forms.py            # Forms: BoardRegisterForm, CommunityForm, AddMemberForm, BoardForm
│   ├── urls.py             # 30+ URL patterns
│   ├── utils.py            # Permission decorators & helpers (minimal, needs expansion)
│   ├── admin.py            # Django admin config
│   ├── migrations/         # 3 migrations (0001_initial, 0002_add_restrictions, 0003_alter_boardmember_board)
│   ├── templates/          # 17 HTML templates (auth/, base, manage_*, detail views)
│   └── static/             # CSS, JS, Django admin assets
├── db.sqlite3              # Database file
├── manage.py               # Django CLI
└── requirements.txt        # Dependencies (Django 5.2, Pillow 10.1.0)
```

---

## Data Models (Current)

### Community
- `id` (PK)
- `name` (CharField, unique)
- `description` (TextField)
- `admin` (FK → User)
- `created_at` (DateTimeField, auto_now_add)

### Board
- `id` (PK)
- `community` (FK → Community, nullable)
- `name` (CharField)
- `description` (TextField)
- `admin` (FK → User)
- `is_private` (BooleanField, default=True)
- `is_published` (BooleanField, default=False)
- `share_token` (CharField, unique)
- `canvas_data` (JSONField, stores visual layout)
- `created_at` (DateTimeField, auto_now_add)
- `published_at` (DateTimeField, nullable)

### BoardMember
- `id` (PK)
- `user` (FK → User)
- `community` (FK → Community)
- `board` (FK → Board, nullable)
- `role` (CharField: admin, moderator, member) — **currently set via session, not enforced via model**
- `restriction` (CharField: read_only, comment_only, full_access)
- `joined_at` (DateTimeField, auto_now_add)
- **Meta:** unique_together = ('user', 'community')

### Like & Comment (Event models)
- Standard fields (board, user/author, timestamps)

---

## Current URL Map

### board/urls.py (30+ routes)

**Auth:**
- `POST /register/` → register()
- `POST /login/` → login_view()
- `GET /logout/` → logout_view()

**Home & Navigation:**
- `GET /` → home() [**PROBLEM: Routes based on admin check**]

**Boards (Member & Admin):**
- `GET /board/view/` → view_board_list() [Member listing]
- `GET /board/manage/` → manage_boards() [Admin listing — **CURRENT LANDING AFTER LOGIN**]
- `GET /board/<id>/` → board_detail()
- `GET /board/view/<token>/` → view_board() [Public/share link]
- `GET /canvas/` → canvas_board() [Create new board]
- `POST /board/<id>/delete/` → delete_board()
- `POST /board/publish/` → publish_board()
- `POST /board/<id>/comment/` → add_comment_to_board()
- `POST /board/<id>/like/` → toggle_like_on_board()

**Communities (New Hierarchy):**
- `GET /communities/` → manage_communities() [**CORRECT ADMIN LANDING, NOT BEING USED**]
- `GET /community/create/` → create_community()
- `GET /community/<id>/` → community_detail()
- `POST /community/<id>/delete/` → delete_community()
- `GET /community/<id>/add-member/` → add_community_member()
- `POST /community/<id>/member/<id>/remove/` → remove_community_member()
- `POST /community/<id>/member/<id>/restriction/` → update_member_restriction()

**Static Pages:**
- `GET /about/` → about.html
- `GET /contact/` → contact.html

---

## Auth Flow & Redirect Chain (Root Cause Analysis)

### Current Broken Flow

1. **User submits login form** → `login_view()` in `board/views.py` (line 66)
2. **Credentials valid** → `login(request, user)` sets session
3. **Redirect to:** `redirect('home')` — **hardcoded in login_view**
4. **Home view** (line 256) checks admin status:
   ```python
   if is_admin:
       return redirect('manage_boards')  # /board/manage/
   else:
       return redirect('view_board_list')  # /board/view/
   ```
5. **Admin lands on:** `/board/manage/` ❌ (wrong, legacy boards view)

### Settings Issue

**File:** `communityboard/settings.py` (line 141)
```python
LOGIN_REDIRECT_URL = 'home'
```

This means even if a `next` parameter exists, or if we want a cleaner flow, we're always bouncing through `home()`.

### Register Flow Issue

**File:** `board/views.py` lines 30–60
```python
if role == 'admin':
    request.session['is_admin'] = True
    return redirect('manage_boards')  # ❌ Old location
return redirect('view_board_list')
```

---

## RBAC & Permission Helpers (Current State)

### utils.py (Very Minimal)

```python
def board_member_required(view_func):
    """Checks if user is in BoardMember table for a board"""
    # Only enforced on board-level views
    
def can_edit_post(user, post):
    """Checks if user authored or moderates post's board"""
```

### Gaps

- ❌ No `is_admin(user)` helper
- ❌ No `is_community_admin(user, community)` helper
- ❌ No `@admin_required` decorator
- ❌ No `@community_admin_required` decorator
- ❌ No server-side enforcement on `/communities/` routes
- ❌ Permission checks rely on session flag (`request.session['is_admin']`) instead of model queries
- ❌ No AuditLog model for logging sensitive actions

### Current Admin Check Locations

- **views.py line 92:** `BoardMember.objects.filter(user=request.user, role='admin').exists()`
- **views.py line 105:** `if not BoardMember.objects.filter(..., role='admin').exists(): redirect('home')`
- **views.py line 349:** Same check in `manage_communities()`

---

## Template Navigation & IA Issues

### base.html (Line 30–35)

```html
{% if user.is_authenticated %}
    <a href="{% url 'manage_communities' %}" class="hover:text-blue-200 transition font-medium text-sm">
        <i class="fas fa-cog"></i> Manage Communities
    </a>
{% endif %}
```

**Problem:** This link shows for ALL authenticated users, not just admins. Members should not see this.

### manage_communities.html

- Correctly checks admin role before rendering
- No breadcrumbs or sidebar
- No role/context indicator

### community_detail.html (Line 42–62)

- Tabs: "Boards" and "Members" ✓
- Create Board button in community context ✓
- Edit/Delete per board ✓
- **Gaps:**
  - No breadcrumb trail (Community Board > Boards)
  - No "Back to Communities" link
  - No settings/archive/restore quick actions
  - No moderation queue visibility
  - No analytics tab

### manage_boards.html

- Exists but is secondary (not a landing page)
- Should only be accessible via community detail

---

## Session & Role Management Issues

### Current Problems

1. **Session flag redundancy:** `request.session['is_admin']` set during registration but **not validated on each request**
2. **Model mismatch:** `BoardMember.role` should be the source of truth, but session flag is used for checks
3. **No role inheritance:** Admins bypass community/board membership checks

### Registration Flow (lines 30–60)

```python
if role == 'admin':
    request.session['is_admin'] = True
    return redirect('manage_boards')  # WRONG URL
```

---

## Permission Enforcement Coverage

### Routes with Checks ✓
- `manage_communities()`: Checks `BoardMember.objects.filter(..., role='admin')`
- `manage_boards()`: Same check
- `community_detail()`: Not shown in snippet, needs verification
- `add_community_member()`: Not shown in snippet, needs verification

### Routes WITHOUT Checks ❌
- `home()`: Routes based on check but no access denial
- `/canvas/`: Only soft check, no 403
- Public pages: No protection needed ✓

---

## Current Feature State

### ✅ Implemented
- User auth (register, login, logout)
- Community CRUD (create, detail, delete)
- Board CRUD (create, edit, delete, publish, archive)
- Member management (add, remove, update restriction)
- Comments and likes system
- Canvas-based board designer
- Share tokens for boards
- Responsive Tailwind UI
- Search/filter on communities and boards

### ⚠️ Partial
- Role-based access control (exists in models, incomplete in enforcement)
- Restriction levels (model exists, not enforced in views)
- Board moderation (comments/likes work, no queue or audit)

### ❌ Missing
- Breadcrumbs and sidebar navigation
- Design tokens/CSS variables
- Proper admin dashboard landing
- Board scheduling feature (published_at exists, not used)
- Moderation queue visibility
- Analytics dashboard
- Audit logs
- Empty states and loading skeletons
- Toast notifications
- Keyboard navigation and ARIA labels (accessibility)

---

## Patch Plan: Step-by-Step Fix

### Phase 1: Fix Admin Post-Login Redirect (30 min)

**Files to modify:**
1. `communityboard/settings.py`
   - Change `LOGIN_REDIRECT_URL = 'home'` → `LOGIN_REDIRECT_URL = '/'`
   
2. `board/views.py` → `home()` function
   - Add role check: if admin → `redirect('manage_communities')`
   - If member → `redirect('view_board_list')`
   
3. `board/views.py` → `login_view()` function
   - Replace `redirect('home')` with role-based logic
   
4. `board/views.py` → `register()` function
   - Fix admin registration redirect to `manage_communities`

### Phase 2: Enhance RBAC (45 min)

**File:** `board/utils.py`
- Add role helpers: `is_admin(user)`, `is_community_admin(user, community)`, `is_community_moderator(user, community)`, `is_member_of_community(user, community)`
- Add decorators: `@admin_required`, `@community_admin_required`, `@member_of_community_required`
- Replace hardcoded checks with helper functions

**Files to update:**
- All views using role checks → use new helpers/decorators

### Phase 3: Fix IA & Navigation (1 hour)

**Files to modify:**
1. `base.html`
   - Show "Manage Communities" only to admins
   - Add role indicator badge
   - Add breadcrumb block

2. `manage_communities.html`
   - Add breadcrumb: "Dashboard > Communities"
   - Add sidebar or header with quick stats

3. `community_detail.html`
   - Add breadcrumb: "Communities > {Community} > Boards"
   - Add "Back to Communities" link
   - Enhance board cards with quick actions
   - Add analytics summary

4. Create `community_sidebar.html` (reusable component)

### Phase 4: Polish UI & Add Features (2 hours)

**Files to modify:**
1. `base.html` & `base_admin.html`
   - Add design tokens (CSS variables)
   - Apply consistent spacing/radii
   - Improve dark mode support
   
2. `board_detail.html`
   - Add tabs: Overview, Posts, Drafts, Moderation, Analytics
   - Add empty states
   - Add quick actions for publish/archive/settings

3. Templates: Add toast/message styling

### Phase 5: Tests & Documentation (1 hour)

**Files to create:**
- `board/tests.py`: Unit tests for role helpers, integration tests for redirects
- `CHANGELOG.md`: Summary of changes
- `fixes.md`: Issues, root causes, fixes with file paths

---

## Acceptance Criteria Checklist

- [ ] Admin logs in → lands on `/communities/` (Manage Communities)
- [ ] Member logs in → lands on `/board/view/` (View Boards)
- [ ] Non-admins cannot access `/communities/` → 403 or redirect
- [ ] Non-admins cannot access `/community/create/` → 403 or redirect
- [ ] Community detail shows boards with metrics (likes, comments)
- [ ] Breadcrumbs and nav show correct hierarchy
- [ ] Role indicator visible in navbar
- [ ] UI is modern, responsive, accessible (WCAG AA)
- [ ] Tests pass: RBAC, routing, critical flows
- [ ] Documentation updated with new admin flow

---

## Next Steps

1. **Implement Phase 1** (redirect fix) — unblock admin experience
2. **Implement Phase 2** (RBAC) — enforce permissions server-side
3. **Implement Phases 3–5** — polish and add features
4. **Test & validate** — manual flows + unit tests
5. **Deploy & monitor** — ensure no regressions

---

**Generated:** 2024-11-16
**Status:** Ready to implement
