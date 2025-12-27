"""
The module provides functionality for managing a karaoke database using DuckDB.

This includes functionalities such as loading or clearing the database,
initializing tables, and adding track data to the database.
"""

from shared_config import *
from secondary_methods import convert_track_type

def load_db(file: str = DB_FILE_PATH) -> DuckDBPyConnection | FileNotFoundError:
    """
    load DuckDB database from the passed file and return connection

    :param file: path to the database file
    :return: database connection

    :raises FileNotFoundError: if the file does not exist
    """
    if not os.path.exists(file): raise FileNotFoundError
    return duckdb.connect(file)


def clear_db() -> None | IOException:
    """
    Drop all tables in the karaoke database

    :raises IOException: if an error occurs during the operation
    """
    tables = ["known_tracks"]
    for table in tables:
        con.execute(f"DROP TABLE IF EXISTS {table};")


def initialize_db() -> None | FileNotFoundError | IOException:
    """
    initialize the karaoke database

    :raises FileNotFoundError: if the file does not exist
    :raises IOException: if an error occurs during the operation
    """
    if not os.path.exists(CREATE_TABLES_PATH): raise FileNotFoundError

    with open(CREATE_TABLES_PATH, "r") as f:
        query = f.read()

    con.execute(query)


def learn_track(track: Track) -> None | IOException:
    """
    Add a new track to the karaoke database

    :param track:
    :return:
    """
    with open(ADD_TRACK_PATH, "r") as f:
        query = f.read()

    track.popularity = 0
    track.blacklisted = False
    con.execute(query, track.__dict__)


def learn_playlist(playlist_id: str) -> None | IOException | InputException | CustomException | SpotifyIdException:
    for track_json in spotify.get_playlist_items(playlist_id=playlist_id).values():
        track = convert_track_type(track_json)
        learn_track(track)


con = load_db(DB_FILE_PATH)

if __name__ == "__main__":
    """"""
    dummy_track = Track(
        track_id="123456789",
        track_name="track_name",
        track_uri="track_uri",
        track_url="track_url",
        track_duration=123456,
        album_uri="album_uri",
        artist_uris=["artist_uris"]
    )

    clear_db()
    print("Database cleared.")

    initialize_db()
    print("Database initialized.")
    #
    # learn_track(dummy_track)
    # print("Dummy added to database.")