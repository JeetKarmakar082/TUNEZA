from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone

class MyUser(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField()
    password = models.CharField(max_length=128)
    last_login = models.DateTimeField(null=True, blank=True)  # ✅ Add this line

    def __str__(self):
        return self.username

    @property
    def is_authenticated(self):
        return True

    @property
    def is_active(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_username(self):
        return self.username


class Song(models.Model):
    name = models.CharField(max_length=255)
    audio_url = models.URLField()
    image_url = models.URLField(blank=True, null=True)
    artist = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.artist or 'Unknown'}"

class Playlist(models.Model):
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE, related_name='playlists')
    songs = models.ManyToManyField(Song, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} playlist"

# class Room(models.Model):
#     name = models.CharField(max_length=255, unique=True)
#     host = models.ForeignKey(MyUser, on_delete=models.CASCADE, related_name='hosted_rooms')
#     participants = models.ManyToManyField(MyUser, related_name='rooms', blank=True)
#     current_song = models.ForeignKey(Song, on_delete=models.SET_NULL, null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return self.name
    
class Room(models.Model):
    name = models.CharField(max_length=100)
    host = models.ForeignKey(MyUser, on_delete=models.CASCADE, related_name='hosted_rooms')
    participants = models.ManyToManyField(MyUser, related_name='joined_rooms', blank=True)
    songs = models.ManyToManyField(Song, related_name='rooms', blank=True)

    def __str__(self):
        return self.name



class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"
