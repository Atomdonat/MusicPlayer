"""
File to develop and debug methods, class and more

Currently developing: Get recently played tracks
"""

from code_backend.shared_config import *
from code_backend.secondary_methods import *
from code_backend.exceptions import *
import code_backend.spotify_web_api as spotify
from code_backend.organize_playlist import remove_playlist_from_playlist
import json



if __name__ == '__main__':
    """"""
    # logging.basicConfig(level=logging.DEBUG, format='%(asctime)s %(message)s')
    #
    # last_played_track = spotify.get_recently_played_tracks(limit=1)
    # track, context = value_from_dict(last_played_track).values()
    # print(track)
    # print(context)

    with open("../../Databases/JSON_Files/backup_6bRkO7PLCXgmV4EJH52iU4_20251229-192840.json", "r") as file:
        backup_dict = json.load(file)

    for track in backup_dict.values():
        print(f"\"{track["uri"]}\"  # {track["name"]}")
