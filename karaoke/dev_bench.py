"""
File to develop and debug methods, class and more

Currently developing: Add tracks to db
"""

from karaoke import *




if __name__ == "__main__":
    """"""
    playlist_id = url_to_uri("https://open.spotify.com/playlist/439GRGyrRa8lcML6cuLtj0?si=dQvVrDEfTLe0IzNEth530Q", to_id=True)
    duck.learn_playlist(playlist_id)
