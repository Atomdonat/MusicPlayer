from code_backend.shared_config import *
from code_backend.secondary_methods import (
    image_to_b64, url_to_uri, split_list_into_chunks, uri_to_id, concat_iterables,
    load_json, value_from_dict, key_from_dict, print_debug, as_list,
    check_spotify_uris, check_spotify_uri, check_spotify_ids, get_invalid_spotify_ids, check_spotify_id,
    check_limits, get_invalid_spotify_uris
)
import code_backend.spotify_web_api as spotify
from code_backend.spotify_web_api import save_playlist_state
from code_backend.exceptions import InputException, CustomException, SpotifyUriException, SpotifyApiException, SpotifyIdException, LimitException

DEFAULT_IMAGE = image_to_b64(Image.open(NO_IMAGE_PATH), 'PNG')


def all_shuffle(collection_tracks: list) -> list:
    """
    Shuffles the given list using the PRNG random.randint(). Every item will occur exactly once.

    :param collection_tracks: list to be shuffled
    :return: shuffled list
    :raises InputException: if input is invalid
    :raises CustomException: If Exception occurs
    """

    if not isinstance(collection_tracks, list):
        raise InputException(item_value=collection_tracks, valid_values="not empty list", valid_types=list)

    try:
        shuffled_collection = []
        shuffle_track_ids = collection_tracks
        while len(shuffle_track_ids) > 0:
            random_position = random.randint(0, len(shuffle_track_ids) - 1)
            current_track_id = shuffle_track_ids[random_position]
            shuffled_collection.append(current_track_id)
            shuffle_track_ids.pop(random_position)
        return shuffled_collection

    except Exception as error:
        raise CustomException(error_message=error, more_infos=f"Exception occurred while shuffling collection: '{collection_tracks}'")


def all_shuffle_dict(collection_tracks: dict) -> dict:
    """
    Shuffles the given dict using the PRNG random.randint(). Every item will occur exactly once.

    :param collection_tracks: dict to be shuffled
    :return: shuffled dict
    :raises InputException: if input is invalid
    :raises CustomException: If Exception occurs
    """

    if not isinstance(collection_tracks, dict):
        raise InputException(item_value=collection_tracks, valid_values="any dict", valid_types=dict)

    try:
        shuffle_track_uris = as_list(collection_tracks, key=True)

        shuffled_track_uris = all_shuffle(shuffle_track_uris)
        return {current_track_uri: collection_tracks[current_track_uri] for current_track_uri in shuffled_track_uris}

    except Exception as error:
        raise CustomException(error_message=error, more_infos=f"Exception occurred while shuffling collection:\n'{json.dumps(collection_tracks, indent=4)}'")


def remove_duplicates(tracks: list[dict], get_removed: bool = False) -> set | tuple[set, set]:
    """
    Removes duplicate tracks (name and artist are the same) from a list of dicts

    :param tracks: list of tracks in the form of {"uri": ..., "name": ..., "artist": ...}
    :param get_removed: True: (no duplicates, removed duplicates); False: no duplicates
    :return: Set of unique Tracks (optional with the removed duplicates)
    :raises InputException: if input is invalid
    :raises CustomException: If Exception occurs
    """

    if not isinstance(tracks, list) or not all(isinstance(i, dict) for i in tracks):
        raise InputException(item_value=tracks, valid_values="list containing dicts", valid_types=list)

    if not isinstance(get_removed, bool):
        raise InputException(item_value=get_removed, valid_values=(True, False), valid_types=bool)

    for current_track in tracks:
        if not set(current_track.keys()) == {"uri", "name", "artist"}:
            raise InputException(item_value=current_track, valid_values="{'uri': ..., 'name': ..., 'artist': ...}", valid_types=dict)

    try:
        uniques = {}
        for current_track in tracks:
            a = current_track["name"] + current_track["artist"]
            # Hash produces unique identifiers, if a collision occurs, the URI gets overwritten by the new one -> no collisions/duplicates
            uniques[sha256(a.encode("utf-8")).hexdigest()] = current_track["uri"]

        all_tracks = set([i["uri"] for i in tracks])
        keep_tracks = set(uniques.values())
        remove_tracks = all_tracks - keep_tracks

        return (keep_tracks, remove_tracks) if get_removed else keep_tracks

    except Exception as error:
        raise CustomException(error_message=error, more_infos=f"Exception occurred while removing duplicates: '[\n{",\n".join(str(i) for i in tracks)}\n''")


# mps: 1
def remove_playlist_from_playlist(target_playlist_id: str, remove_playlist_id: str) -> None:
    """
    Removes all tracks contained in the remove Playlist from the target Playlist

    :param target_playlist_id: Spotify Playlist ID to remove tracks from
    :param remove_playlist_id: Spotify Playlist ID containing tracks to remove

    :return:

    :raises SpotifyIdException: if spotify id is invalid
    """

    if not check_spotify_id(spotify_id=target_playlist_id):
        raise SpotifyIdException(invalid_id=target_playlist_id, id_type="playlist")

    if not check_spotify_id(spotify_id=remove_playlist_id):
        raise SpotifyIdException(invalid_id=remove_playlist_id, id_type="playlist")

    tracks_to_remove = spotify.get_playlist_items(playlist_id=remove_playlist_id)

    spotify.remove_playlist_items(playlist_id=target_playlist_id, track_uris=as_list(tracks_to_remove, key=True))


def organize_collection(collection_uri: str, **kwargs) -> None:
    """
    Reorganizes the given Playlist and either creates new Playlist or updates existing Playlist. (If successful, either a new Playlist appears in Spotify or Playlist Content changed)

    Supported kwargs:
        - ``shuffle=True`` -> shuffle collection tracks
        - ``remove=['duplicate']`` -> remove duplicate tracks
        - ``remove=['remove_string']`` -> removes tracks containing 'remove_string' (supports regex pattern)
        - ``backup_to=path/to/save/dir`` -> backup the collection before reorganizing into the passed directory

    :param collection_uri: Spotify Collection URI to organize
    :param kwargs: valid kwargs:
    :return: New/Updated Playlist in Spotify
    :raises InputException: if input is invalid
    :raises SpotifyApiException: if Exception related to Spotify API occurs
    :raises SpotifyUriException: if spotify uri is invalid
    :raises FileNotFoundError: if backup_to path does not exist
    """

    if not check_spotify_uri(collection_uri):
        raise SpotifyUriException(invalid_uri=collection_uri)

    collection_id, collection_type = uri_to_id(spotify_uri=collection_uri, get_type=True)

    # Process Keyword Arguments
    shuffle_tracks = bool("shuffle" in kwargs and kwargs["shuffle"])  # shuffle exists and is True
    remove_tracks = list(kwargs["remove"] if "remove" in kwargs else [])
    if "backup_to" in kwargs:
        backup_dir = kwargs["backup_to"]
        if not os.path.isdir(backup_dir):
            raise FileNotFoundError(f"Backup directory '{backup_dir}' does not exist.")
    else:
        backup_dir = None

    def invalid_fetch(uri: str, items: dict) -> bool:
        if len(items) < 1:
            print(SpotifyApiException(message=(
                f"\n{CRED}Could not fetch items of '{uri}' while organizing collection.\n"
                f"{CORANGE}Either an error occurred with the request or the collection does not contain any tracks{TEND}\n"
            )))
            return True
        return False

    # Fetch tracks from the collection and get relevant data
    match collection_type:
        case "album":
            # Note: ignoring markets return all tracks
            collection_tracks = spotify.get_album_tracks(album_id=collection_id, ignore_market=True)
            if invalid_fetch(uri=collection_uri, items=collection_tracks): return

            collection = spotify.get_album(album_id=collection_id)
            collection_owner_id = [current_artist['id'] for current_artist in collection['artists']][0]
            collection_owner_name = collection["artists"][0]["name"]
            collection_owner_type = "Artist"
            old_description = f""

        case "playlist":
            collection_tracks = spotify.get_playlist_items(playlist_id=collection_id)
            if invalid_fetch(uri=collection_uri, items=collection_tracks): return

            collection = spotify.get_playlist(playlist_id=collection_id)
            collection_owner_id = collection[collection_uri]['owner']['id']
            collection_owner_name = collection[collection_uri]['owner']['display_name']
            collection_owner_type = "User"
            old_description = collection[collection_uri]['description']

        case _:
            raise InputException(item_value=collection_uri, valid_values=("album", "playlist"), valid_types=str)

    # create a Playlist if not yours
    current_user_id = value_from_dict(spotify.get_current_users_profile())['id']
    if collection_owner_id != current_user_id:
        new_playlist = spotify.create_playlist(
            user_id=current_user_id,
            name=f"{collection[collection_uri]["name"]}",
            public=True,
            collaborative=False,
            description=f"reshuffled Playlist of {collection[collection_uri]["name"]} created by {collection_owner_type} {collection_owner_name}"
        )

        collection_id = uri_to_id(key_from_dict(new_playlist))
        spotify.add_custom_playlist_cover_image(playlist_id=collection_id, b64_image=DEFAULT_IMAGE)

    # update the Playlist name if it is yours (optional step)
    else:
        if backup_dir:
            save_file = os.path.join(backup_dir, f"backup_{collection_id}_{datetime.now().strftime("%Y%m%d-%H%M%S")}.json")
            save_playlist_state(playlist_id=collection_id, filepath=save_file)

        new_description = f"reshuffled Playlist" if old_description == "" else old_description
        spotify.change_playlist_details(
            playlist_id=collection_id,
            name=collection[collection_uri]["name"],
            public=True,
            collaborative=False,
            description=new_description
        )

    # Shuffle Tracks if wanted (get RNG on what duplicated tracks to remove)
    if shuffle_tracks:
        collection_tracks = all_shuffle_dict(collection_tracks)

    # Remove unwanted Tracks
    tracks_to_keep = set(collection_tracks.keys())
    while len(remove_tracks) > 0:
        match remove_tracks[0]:
            case "duplicate":
                # Two Tracks are duplicated if both track name and artist ID match
                hashable_collection_tracks = [
                    {
                        "uri": current_track_uri,
                        "name": current_track["name"],
                        "artist": current_track["artists"][0]["id"]
                    }
                    for current_track_uri, current_track in collection_tracks.items()
                    if not current_track_uri.startswith("spotify:local:") # ignore local tracks
                ]
                tracks_to_keep = remove_duplicates(tracks=hashable_collection_tracks)

            case _:
                for current_track_uri, current_track in collection_tracks.items():
                    # remove track if pattern matches
                    # Note: Can remove Tracks "unintentionally" e.g. if pattern is "Live in" (Live/Concert Version),
                    #  "Live in the moment" by 'Portugal. The Man' gets removed
                    if re.search(pattern=remove_tracks[0], string=current_track["name"], flags=re.IGNORECASE):
                        tracks_to_keep.remove(current_track_uri)

        remove_tracks.pop(0)

    if tracks_to_keep:
        collection_tracks = list(tracks_to_keep)

    # Shuffle Tracks if wanted (Shuffle again, to avoid "bias" after removing multiple tracks)
    if shuffle_tracks:
        collection_tracks = all_shuffle(list(collection_tracks))

    spotify.update_playlist_items(playlist_id=collection_id, track_uris=collection_tracks)


def playlist_from_albums(album_ids: list[str], playlist_name: str, public: bool = True, collaborative: bool = False, description: str = None, get_id: bool = False) -> None | dict:
    """
    Create a playlist from a collection of albums.

    :param album_ids: list of Spotify Album IDs
    :param playlist_name: name for the new playlist
    :param public: whether the new playlist should be public
    :param collaborative: whether the new playlist should be collaborative
    :param description: What Description the new playlist should have (None: List of Album Names)
    :param get_id: Whether to return the playlist
    :return: None or Dict containing Spotify Playlist, in the form of {playlist_uri: playlist}
    :raises InputException: if input is invalid
    :raises SpotifyIdException: if spotify id is invalid
    """

    if not check_spotify_ids(spotify_ids=album_ids):
        invalid_ids = get_invalid_spotify_ids(spotify_ids=album_ids)
        raise SpotifyIdException(invalid_id=", ".join(invalid_ids), id_type="album")

    if not isinstance(playlist_name, str):
        raise InputException(item_value=playlist_name, valid_values="(suitable playlist name)", valid_types=str)

    if not isinstance(public, bool):
        raise InputException(item_value=public, valid_values=(True, False), valid_types=bool)

    if not isinstance(collaborative, bool):
        raise InputException(item_value=collaborative, valid_values=(True, False), valid_types=bool)

    if description is not None and not isinstance(description, str):
        raise InputException(item_value=description, valid_values="(suitable playlist description)", valid_types=str)

    if not isinstance(get_id, bool):
        raise InputException(item_value=get_id, valid_values=(True, False), valid_types=bool)

    # Fetch Track
    album_tracks = set()
    for album_id in album_ids:
        album_tracks.update(set(spotify.get_album_tracks(album_id=album_id)))
    print_debug(f"Albums tracks: {album_tracks}")
    shuffled_tracks = all_shuffle(list(album_tracks))

    # Create Playlist
    if description is None:
        album_names = [current_album['name'] for current_album in spotify.get_several_albums(album_ids).values()]
        description = f"Collected Tracks from Albums: {", ".join(album_names)}"

    new_playlist = spotify.create_playlist(
        user_id=value_from_dict(spotify.get_current_users_profile())['id'],
        name=playlist_name,
        public=public,
        collaborative=collaborative,
        description=description
    )
    new_playlist_id = uri_to_id(key_from_dict(new_playlist))

    # Add Tracks to Playlist
    spotify.add_items_to_playlist(
        playlist_id=new_playlist_id,
        track_uris=shuffled_tracks
    )

    if get_id:
        return spotify.get_playlist(playlist_id=new_playlist_id)

    return None


if __name__ == '__main__':
    """"""
    # save_playlist_state("5kuT9ddlqoiZjW7cgnDv2X", "/home/simon/git_repos/MusicPlayer/code_backend/development_and_testing/debugging.json")
    organize_collection(
        collection_uri="spotify:playlist:6bRkO7PLCXgmV4EJH52iU4",
        remove=['duplicate'],
        shuffle=True,
        # backup_to="/home/simon/git_repos/MusicPlayer/Databases/JSON_Files"
    )
