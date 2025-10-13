// main.js
// Replace with your Jamendo client id
const JAMENDO_CLIENT_ID = "d75800df";

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        let cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            let cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Only run if elements exist
document.addEventListener('DOMContentLoaded', function () {
    const searchBtn = document.getElementById('searchBtn');
    const searchInput = document.getElementById('searchInput');
    const results = document.getElementById('results');

    if (!searchBtn || !searchInput || !results) return;

    searchBtn.addEventListener('click', function () {
        const q = searchInput.value.trim();
        if (!q) return;
        searchSongs(q);
    });

    async function searchSongs(query) {
        results.innerHTML = '<p>Searching...</p>';
        try {
            const url = `https://api.jamendo.com/v3.0/tracks/?client_id=${JAMENDO_CLIENT_ID}&format=json&limit=12&search=${encodeURIComponent(query)}&include=musicinfo+lyrics&audioformat=mp31`;
            const resp = await fetch(url);
            const data = await resp.json();
            const list = data.results || [];
            if (list.length === 0) {
                results.innerHTML = '<p>No songs found.</p>';
                return;
            }
            results.innerHTML = '';
            list.forEach(track => {
                const div = document.createElement('div');
                div.className = 'song-card';
                const img = track.album_image || '';
                const name = track.name || 'Untitled';
                const artist = track.artist_name || 'Unknown';
                const audio = track.audio || track.audio_download || '';
                div.innerHTML = `
                    <img src="${img}" alt="${name}">
                    <h4>${name}</h4>
                    <p style="font-size:13px;">${artist}</p>
                    <audio controls style="width:100%;"><source src="${audio}" type="audio/mpeg"></audio>
                    <div style="margin-top:8px;">
                        <button class="add-btn">Add to Playlist</button>
                    </div>
                `;
                // Add handler to send to backend
                div.querySelector('.add-btn').addEventListener('click', () => {
                    addToPlaylist({name, audio_url: audio, image_url: img, artist});
                });
                results.appendChild(div);
            });
        } catch (err) {
            console.error(err);
            results.innerHTML = '<p>Error searching songs.</p>';
        }
    }

    function addToPlaylist(songData) {
        const csrftoken = getCookie('csrftoken');
        fetch('/playlist/add/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': csrftoken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: new URLSearchParams({
                name: songData.name,
                audio_url: songData.audio_url,
                image_url: songData.image_url,
                artist: songData.artist
            })
        })
        .then(resp => resp.json())
        .then(data => {
            if (data.status === 'ok') {
                alert('Added to playlist!');
            } else {
                alert('Could not add to playlist.');
            }
        })
        .catch(err => {
            console.error(err);
            alert('Error adding to playlist.');
        });
    }
});
