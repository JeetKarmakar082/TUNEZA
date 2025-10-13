from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import logout_view

urlpatterns = [
    path('home/',views.home_view, name="home"),
    path('music/', views.music_view, name='music'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', logout_view, name='logout'),

    # Playlist
    path('playlist/', views.playlist_view, name='playlist'),
    path('playlist/add/', views.add_to_playlist, name='add_to_playlist'),
    path('playlist/remove/<int:song_id>/', views.remove_from_playlist, name='remove_from_playlist'),

    # Rooms
    path('rooms/', views.room_view, name='room'),
    path('room/<int:room_id>/', views.room_detail, name='room_detail'),
    path('room/<int:room_id>/add-song/', views.add_room_song, name='add_room_song'),
    path('room/<int:room_id>/remove-song/<int:song_id>/', views.remove_room_song, name='remove_room_song'),
    path('rooms/create/', views.create_room, name='create_room'),
    path('rooms/join/<int:room_id>/', views.join_room, name='join_room'),

    # about us
    path('about/', views.about, name='about'),

    # contact us
    path('contact/', views.contact_us, name='contact_us'),

    # admin dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/delete/<int:id>/', views.delete_user, name='delete_user'), 
]
