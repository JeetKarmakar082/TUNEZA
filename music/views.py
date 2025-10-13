from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponseBadRequest
from .models import Song, Playlist, Room, Contact, MyUser
from django.views.decorators.csrf import csrf_exempt


def home_view(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def contact_us(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        if name and email and subject and message:
            Contact.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            messages.success(request, "Thank you for contacting us!")
            return redirect('contact_us')
        else:
            messages.error(request, "All fields are required.")
    return render(request, 'contact_us.html')


def admin_dashboard(request):
    users = MyUser.objects.all()
    playlists = Playlist.objects.all()
    rooms = Room.objects.all()
    contacts = Contact.objects.all()
    return render(request, 'admin_dashboard.html', {
        'users': users,
        'playlists': playlists,
        'rooms': rooms,
        'contacts': contacts
    })

def delete_user(request,id):
    u=get_object_or_404(MyUser, id=id)
    u.delete()
    return redirect('admin_dashboard')


def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return render(request, 'signup.html')

        if MyUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return render(request, 'signup.html')

        if MyUser.objects.filter(email=email).exists():
            messages.error(request, "Email already in use.")
            return render(request, 'signup.html')

        user = MyUser(username=username, email=email, password=password1)  # No hashing
        user.save()
        messages.success(request, "Account created! Head to login")

        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        return redirect('music')
    return render(request, 'signup.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('music')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def music_view(request):
    playlist = Playlist.objects.filter(user=request.user).first()
    playlist_songs = playlist.songs.all() if playlist else []
    return render(request, 'music.html', {'playlist_songs': playlist_songs})


@login_required
def playlist_view(request):
    playlist = Playlist.objects.filter(user=request.user).first()
    songs = playlist.songs.all() if playlist else []
    return render(request, 'playlist.html', {'playlist': songs})


@login_required
def add_to_playlist(request):
    if request.method == "POST":
        name = request.POST.get('name')
        audio_url = request.POST.get('audio_url')
        image_url = request.POST.get('image_url')
        artist = request.POST.get('artist')

        if not (name and audio_url):
            return HttpResponseBadRequest("Missing song data.")

        song, created = Song.objects.get_or_create(
            name=name,
            audio_url=audio_url,
            image_url=image_url or '',
            artist=artist or ''
        )

        playlist, _ = Playlist.objects.get_or_create(user=request.user)
        playlist.songs.add(song)

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'status': 'ok', 'song_id': song.id})

        messages.success(request, f"Added '{song.name}' to your playlist.")
        return redirect('playlist')

    return HttpResponseBadRequest("Invalid method.")


@login_required
def remove_from_playlist(request, song_id):
    playlist = Playlist.objects.filter(user=request.user).first()
    if playlist:
        song = get_object_or_404(Song, id=song_id)
        playlist.songs.remove(song)
    return redirect('playlist')


@login_required
def room_view(request):
    rooms = Room.objects.all()
    return render(request, 'room.html', {'rooms': rooms})


@login_required
def create_room(request):
    if request.method == 'POST':
        room_name = request.POST.get('room_name')
        if Room.objects.filter(name=room_name).exists():
            messages.error(request, "Room name already exists.")
        else:
            room = Room.objects.create(name=room_name, host=request.user)
            room.participants.add(request.user)
            messages.success(request, f"Room '{room_name}' created.")
        return redirect('room')
    return render(request, 'room.html')


@login_required
def join_room(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    room.participants.add(request.user)
    messages.success(request, f"You joined '{room.name}'.")
    return redirect('room')


@login_required
def room_detail(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    participants = room.participants.all()
    songs = room.songs.all()
    return render(request, 'room_detail.html', {
        'room': room,
        'participants': participants,
        'songs': songs,
    })


@login_required
def add_room_song(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Only POST allowed"}, status=405)

    # Get POST data
    song_name = request.POST.get("song_name")
    audio_url = request.POST.get("audio_url")
    image_url = request.POST.get("image_url", "")
    artist = request.POST.get("artist", "")

    if not song_name or not audio_url:
        return JsonResponse({"status": "error", "message": "Missing song name or URL"}, status=400)

    # Create or get the song
    song, created = Song.objects.get_or_create(
        name=song_name,
        audio_url=audio_url,
        defaults={"image_url": image_url, "artist": artist}
    )

    # Add song to the room
    room.songs.add(song)
    room.save()

    return JsonResponse({"status": "ok", "song_id": song.id})


from django.views.decorators.http import require_POST

@login_required
@require_POST
def remove_room_song(request, room_id, song_id):
    room = get_object_or_404(Room, id=room_id)
    song = get_object_or_404(Song, id=song_id)
    if song in room.songs.all():
        room.songs.remove(song)
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error', 'message': 'Song not in room'}, status=400)
