""""""

from karaoke.shared_config import *


@dataclass
class Track:
    """
    Basic track information.

    :param track_id: Spotify ID of the track.
    :param track_name: Name of the track.
    :param track_uri: Spotify URI of the track.
    :param track_url: Spotify URL of the track.
    :param track_duration: Duration of the track in milliseconds.
    :param album_uri: Spotify URI of the album.
    :param artist_uris: Comma-separated list containing the artists' Spotify URIs.
    :param popularity: Popularity of the track (must be >=0).
    :param blacklisted: Whether the track is blacklisted.
    """
    track_id: str
    track_name: str
    track_uri: str
    track_url: str
    track_duration: int
    album_uri: str
    artist_uris: list[str]
    popularity: int = 0
    blacklisted: bool = False

    def __hash__(self):
        return hash(self.track_uri)


@dataclass
class Artist:
    """
    Basic artist information.

    :param artist_uri: Spotify URI of the artist.
    :param popularity: Popularity of the artist (must be >=0).
    :param blacklisted: Whether the artist is blacklisted.
    """
    artist_uri: str
    popularity: float = 0
    blacklisted: bool = False

    def __hash__(self):
        return hash(self.artist_uri)


class QueueMode(Enum):
    """

    Enumerations:
        - open: Represents an open mode for general-purpose usage.
        - popular: Denotes a mode based on popularity metrics.
        - sanctioned: Indicates a mode for special or authorized usage.
    """
    open = 0
    popular = 1
    sanctioned = 2

# Todo: add DB calls
class TrackQueue:
    """"""

    def __init__(self, stages: list[tuple[int, int]] = None):
        """
        stages examples:

        - First 3 hours open, the next 3 hours popular, till the end sanctioned => `stages=[(0, 0), (3, 1), (6, 2)]`

        :param stages: list of tuples defining the queue stages (<time_since_beginning>, <QueueMode>)
        """
        self.creation_time: int = int(time.time())
        self.queue: set[Track] = set()
        self.duration_left: int = 0
        self.__mode: QueueMode = QueueMode.open

        if stages:
            for i, j in stages:
                if i < 0: raise ValueError(f"The stages {stages} contain invalid time offsets.")
                if j not in QueueMode: raise ValueError(f"The stages {stages} contain invalid Queue modes.")
        self.stages = stages if stages else [(0, QueueMode.open), (3, QueueMode.popular), (6, QueueMode.sanctioned)]

    def add_track(self, track: Track):
        """
        Adding the track if either of these three conditions is met:

        Conditions:
            1. The Queue allows any track
            2. The Queue allows only popular tracks, and the track's popularity is larger than the threshold
            3. The Queue allows only sanctioned tracks, and the track is not blacklisted

        :param track: Instance of type Track
        """
        match (self.mode, track.popularity >= POPULARITY_THRESHOLD, track.blacklisted):
            case (QueueMode.open, _, _) | (QueueMode.popular, True, False) | (QueueMode.sanctioned, _, False):
                self.queue.add(track)
                self.duration_left += track.track_duration

            # popularity < threshold (Counterpart to 2nd positive condition)
            case (QueueMode.popular, False, _):
                print(f"Track {track.track_name} does not meet the popularity threshold.")
                return

            # !QueueMode.open AND blacklisted (Counterpart to 3rd positive condition)
            case (QueueMode.sanctioned | QueueMode.popular, _, True):
                print(f"Track {track.track_name} is blacklisted.")
                return

            # else
            case _:
                print(f"Unable to add track {track.track_name}.")
                return

    def remove_track(self, track: Track):
        """"""
        if track in self.queue:
            self.queue.remove(track)
            self.duration_left -= track.track_duration
        else:
            print(f"Track {track.track_name} not found in queue.")

    def get_next_tracks(self) -> set[Track]:
        tracks = self.queue.copy()
        self.queue.clear()
        return tracks

    def print_time_left(self, remaining_time: bool = False):
        """"""
        if remaining_time:
            total_seconds = self.duration_left // 1000
            t = time.gmtime(total_seconds)
            print(time.strftime("Time remaining: %Hh %Mmin %Ss", t))
            return

        future = datetime.now() + timedelta(milliseconds=self.duration_left)
        print("Finished at", future.strftime("%H:%M:%S, %d.%m.%Y"))

    @property
    def mode(self) -> QueueMode:
        """"""
        return self.__mode

    @mode.setter
    def mode(self, new_mode: QueueMode):
        """"""
        if new_mode not in QueueMode: raise TypeError("The new mode must be an instance of QueueMode.")
        self.__mode = new_mode

    def load_queue(self, filepath) -> None:
        if not os.path.exists(filepath): raise FileNotFoundError(f"File does not exist ({filepath}).")

        with open(filepath, 'rb') as file:
            self.queue = pickle.load(file)

    def save_queue(self, filepath):
        if not os.path.exists(os.path.split(filepath)[0]): raise FileNotFoundError(f"Path to File does not exist ({filepath}).")

        with open(filepath, 'wb') as file:
            pickle.dump(self.queue, file)


if __name__ == "__main__":
    """"""
