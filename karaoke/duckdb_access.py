"""
The module provides functionality for managing a karaoke database using DuckDB.

This includes functionalities such as loading or clearing the database,
initializing tables, and adding track data to the database.
"""

from karaoke.shared_config import *
from karaoke.karaoke_classes import Track, Artist
from karaoke.secondary_methods import convert_track_type


class KaraokeDatabase:

    def __init__(self, file: str = DB_FILE_PATH):
        if not os.path.exists(file): raise FileNotFoundError
        self._con = duckdb.connect(file)

        self.db = self.DB_Database(self)
        self.artist = self.DB_Artist(self)
        self.track = self.DB_Track(self)

    class DB_Database:
        def __init__(self, karaoke_db: KaraokeDatabase):
            self._con = karaoke_db._con

        def clear_db(self) -> None | IOException:
            """
            Drop all tables in the karaoke database

            :raises IOException: if an error occurs during the operation
            """
            tables = ["known_tracks"]
            for table in tables:
                self._con.execute(f"DROP TABLE IF EXISTS {table};")

        def initialize_db(self) -> None | FileNotFoundError | IOException:
            """
            initialize the karaoke database

            :raises FileNotFoundError: if the file does not exist
            :raises IOException: if an error occurs during the operation
            """
            if not os.path.exists(CREATE_TABLES_PATH): raise FileNotFoundError

            with open(CREATE_TABLES_PATH, "r") as f:
                query = f.read()

            self._con.execute(query)

    class DB_Artist:
        def __init__(self, karaoke_db: KaraokeDatabase):
            self._con = karaoke_db._con

        def get_artist_stats(self, artist_uri: str):
            query_response = self._con.execute(
                """
                SELECT AVG(track.popularity),
                       COUNT(*) FILTER (WHERE track.blacklisted)
                FROM known_tracks
                WHERE list_contains(track.artist_uris, ?);
                """, [artist_uri]
            )
            artist_stats = query_response.fetchone()

            return {
                "average_popularity": artist_stats[0],
                "blacklisted": artist_stats[1] >= ARTIST_BLACKLISTED_THRESHOLD
            }

        def set_artist_stats(self, artist_uri: str) -> None | IOException:
            artist_stats = self.get_artist_stats(artist_uri)
            artist = Artist(
                artist_uri=artist_uri,
                popularity=int(artist_stats["average_popularity"]),
                blacklisted=bool(artist_stats["blacklisted"]),
            )

            self._con.execute(
                """
                INSERT INTO known_artists (artist_uri, artist)
                VALUES (?, ?)
                ON CONFLICT (artist_uri) DO UPDATE
                    SET artist = excluded.artist;
                """, [artist_uri, asdict(artist)],
            )

            if bool(artist_stats["blacklisted"]):
                self._con.execute(
                    """
                    UPDATE known_tracks
                    SET track.blacklisted = TRUE
                    WHERE list_contains(track.artist_uris, ?);
                    """, [artist_uri]
                )

        def update_artists(self):
            artists = self._con.execute(
                """
                SELECT unnest(track.artist_uris) AS artist_uri
                FROM known_tracks;
                """
            ).fetchall()
            for artist_uri in artists:
                self.set_artist_stats(artist_uri[0])

    class DB_Track:
        def __init__(self, karaoke_db: KaraokeDatabase):
            self._con = karaoke_db._con

        def learn_track(self, track: Track) -> None | IOException:
            """"""

            track.popularity = 0
            # Check whether any artist is blacklisted
            query_response = self._con.execute(
                """
                SELECT COUNT(*) FILTER (WHERE artist.blacklisted)
                FROM known_artists
                WHERE artist_uri IN ?
                """, [track.artist_uris])
            track.blacklisted = bool(query_response.fetchone()[0])

            self._con.execute(
                """
                INSERT OR IGNORE
                INTO known_tracks
                VALUES (?, ?)
                """, [track.track_id, asdict(track)]
            )

        def learn_playlist(self, playlist_id: str) -> None | IOException | InputException | CustomException | SpotifyIdException:
            for track_json in spotify.get_playlist_items(playlist_id=playlist_id).values():
                track = convert_track_type(track_json)
                self.learn_track(track)

        def get_track(self, **kwargs):
            track = self._con.execute(
                """SELECT track
                   FROM known_tracks
                   WHERE track_uri = ?;
                """, [kwargs["track_uri"]]
            ).fetchone()[0]
            return Track(**track)

        def set_track(self, track: Track) -> None | IOException:
            """"""
            self._con.execute(
                """
                UPDATE known_tracks
                SET track = ?
                WHERE track_uri = ?;
                """, [asdict(track), track.track_uri]
            )


KARAOKE_DATABASE = KaraokeDatabase()

if __name__ == "__main__":
    """"""

    KARAOKE_DATABASE.db.clear_db()
    KARAOKE_DATABASE.db.initialize_db()
    playlist_id = url_to_uri("https://open.spotify.com/playlist/439GRGyrRa8lcML6cuLtj0?si=dQvVrDEfTLe0IzNEth530Q", to_id=True)
    KARAOKE_DATABASE.track.learn_playlist(playlist_id)

    KARAOKE_DATABASE.artist.update_artists()

    print(KARAOKE_DATABASE.track.get_track(track_uri="2RhzslWWnXHOTfasiDnrIw", test="test"))
