from django.urls import path
from . import views
from django.shortcuts import render
# Here views.function_name refers to the function defined in views.py
urlpatterns = [
    # Auth
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Board
    path('', views.home, name='home'),
    path('board/view/', views.view_board_list, name='view_board_list'),
    path('board/manage/', views.manage_boards, name='manage_boards'),
    path('board/<int:board_id>/delete/', views.delete_board, name='delete_board'),
    path('boards/create/', views.create_board, name='create_board'),
    
    path('canvas/', views.canvas_board, name='canvas_board'),
    path('board/<int:board_id>/edit/', views.edit_board, name='edit_board'),
    path('board/publish/', views.publish_board, name='publish_board'),
    path('board/view/<str:share_token>/', views.view_board, name='view_board'),
    path('board/<int:board_id>/', views.board_detail, name='board_detail'),
    path('board/<int:board_id>/comment/', views.add_comment_to_board, name='add_comment_to_board'),
    path('board/<int:board_id>/like/', views.toggle_like_on_board, name='toggle_like_on_board'),
    
    # Community Management
    path('communities/', views.manage_communities, name='manage_communities'),
    path('community/create/', views.create_community, name='create_community'),
    path('community/<int:community_id>/', views.community_detail, name='community_detail'),
    path('community/<int:community_id>/add-member/', views.add_community_member, name='add_community_member'),
    path('community/<int:community_id>/member/<int:member_id>/remove/', views.remove_community_member, name='remove_community_member'),
    path('community/<int:community_id>/member/<int:member_id>/restriction/', views.update_member_restriction, name='update_member_restriction'),
    path('community/<int:community_id>/delete/', views.delete_community, name='delete_community'),

        # Member Community Views
        path('my-communities/', views.member_communities, name='member_communities'),
        path('discover-communities/', views.community_discovery, name='community_discovery'),
    
    # Static pages
    path('about/', lambda r: render(r, 'about.html'), name='about'),
    path('contact/', lambda r: render(r, 'contact.html'), name='contact'),
]