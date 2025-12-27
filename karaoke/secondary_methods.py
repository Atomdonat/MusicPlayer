""""""
from code_backend.exceptions import InputException
from shared_config import *


def convert_track_type(track: dict) -> Track:
    """"""
    if not isinstance(track, dict):
        raise InputException(item_value=track, valid_values="valid track dict", valid_types=dict)

    return Track(
        track_id=track["id"],
        track_name=track["name"],
        track_uri=track["uri"],
        track_url=track["external_urls"]["spotify"],
        track_duration=track["duration_ms"],
        album_uri=track["album"]["uri"],
        artist_uris=[artist["uri"] for artist in track["artists"]],
    )