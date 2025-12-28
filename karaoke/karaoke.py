""""""

from karaoke.shared_config import *
from karaoke.duckdb_access import KaraokeDatabase, KARAOKE_DATABASE
from karaoke.karaoke_classes import Artist, Track, TrackQueue

class KaraokeApp:
    """"""
    def __init__(self, update_interval: int = 5):
        if not isinstance(update_interval, int) or update_interval < 0:
            raise InputException(item_value=update_interval, valid_values="positive integers", valid_types=int)

        self.queue: TrackQueue = TrackQueue()
        self.database: KaraokeDatabase = KARAOKE_DATABASE

        self.queue_keep_alive: bool = True
        self.update_interval: int = update_interval

        thread_queue = threading.Thread(target=self._queue_thread, args=(self.queue,))
        thread_queue.start()

    def _queue_thread(self, queue: TrackQueue):
        """"""
        while self.queue_keep_alive:
            time.sleep(self.update_interval * 60)

            queued_tracks: set[Track] = queue.get_next_tracks()
            if not bool(queued_tracks): continue

            next_track_uris: List[str] = [track.track_uri for track in queued_tracks]
            spotify.add_several_items_to_playback_queue(next_track_uris)

    def enqueue_track(self, track_url: str):
        track_uri = url_to_uri(track_url, to_id=False)
        if not check_spotify_uri(spotify_uri=track_uri):
            raise SpotifyUriException(invalid_uri=track_uri, uri_type="track")


        self.database.track.learn_track()



if __name__ == '__main__':
    """"""




