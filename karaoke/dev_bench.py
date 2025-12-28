"""
File to develop and debug methods, class and more

Currently developing:
"""
from karaoke.shared_config import *
from karaoke.karaoke import *
from karaoke.karaoke_classes import Track, TrackQueue, Artist
from karaoke.duckdb_access import KaraokeDatabase


if __name__ == "__main__":
    """"""
    queue_ = TrackQueue()
    karaoke_db = KaraokeDatabase()

    track: Track = karaoke_db.track.get_track(track_uri="2RhzslWWnXHOTfasiDnrIw")
    queue_.add_track(track)

    # queue_.save_queue("/home/simon/git_repos/MusicPlayer/karaoke/data/test.queue")
    queue_.load_queue("/home/simon/git_repos/MusicPlayer/karaoke/data/test.queue")
    print(queue_.queue)