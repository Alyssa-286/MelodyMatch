import pickle
import streamlit as st
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

# --- PAGE CONFIGURATION (Official Dark Theme) ---
# This is the best way to set a theme and should be the first Streamlit command.
st.set_page_config(
    page_title="Music Recommender",
    layout="wide",
    initial_sidebar_state="auto",
)

# --- CACHED FUNCTIONS FOR PERFORMANCE ---

# Cache the Spotify client connection so it's not re-created on every interaction.
@st.cache_resource
def get_spotify_client():
    CLIENT_ID = "b24673b14346411583a3177610b3c5ae"
    CLIENT_SECRET = "12671150320a4f6185ed2ce53936b01a"
    client_credentials_manager = SpotifyClientCredentials(client_id=CLIENT_ID, client_secret=CLIENT_SECRET)
    return spotipy.Spotify(client_credentials_manager=client_credentials_manager)

# Cache the data loading to avoid reading from disk on every script run.
@st.cache_resource
def load_data():
    music = pickle.load(open('df.pkl', 'rb'))
    similarity = pickle.load(open('similarity.pkl', 'rb'))
    return music, similarity

# Cache the API call to get album covers. If we ask for the same cover again,
# Streamlit will return the stored result instead of making a new API call.
@st.cache_data
def get_song_album_cover_url(song_name, artist_name, _sp):
    """
    Fetches the album cover URL for a song from Spotify.
    The _sp client is passed as an argument to be compatible with caching.
    """
    search_query = f"track:{song_name} artist:{artist_name}"
    results = _sp.search(q=search_query, type="track", limit=1)

    if results and results["tracks"]["items"]:
        track = results["tracks"]["items"][0]
        return track["album"]["images"][0]["url"]
    else:
        # Return a default placeholder image if not found
        return "https://i.postimg.cc/0QNxYz4V/social.png"


# --- MAIN APPLICATION LOGIC ---

# Get the Spotify client and data using the cached functions
sp = get_spotify_client()
music, similarity = load_data()

st.header('Music Recommender System')

# Use a more descriptive variable name
selected_song_name = st.selectbox(
    "Type or select a song from the dropdown",
    music['song'].values
)

if st.button('Show Recommendation'):
    # Find the index and distances for the selected song
    song_index = music[music['song'] == selected_song_name].index[0]
    distances = sorted(list(enumerate(similarity[song_index])), reverse=True, key=lambda x: x[1])

    st.subheader("Here are your recommendations:")

    # Use a clean loop instead of repeating code
    cols = st.columns(5)
    for i, col in enumerate(cols):
        # Get info for the i-th recommendation (starting from the second most similar)
        rec_index = distances[i + 1][0]
        rec_song_name = music.iloc[rec_index].song
        rec_artist_name = music.iloc[rec_index].artist
        
        # Get the album cover using our cached function
        rec_poster_url = get_song_album_cover_url(rec_song_name, rec_artist_name, sp)

        with col:
            st.image(rec_poster_url)
            st.text(rec_song_name)
            st.caption(rec_artist_name) # Using caption for the artist looks cleaner