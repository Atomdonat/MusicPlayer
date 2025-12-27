"""
File containing dataclasses (-> structs) for the karaoke module.
"""

import duckdb
import json
import os
import time
import threading

from datetime import datetime, timedelta
from dataclasses import dataclass
from duckdb import (IOException, DuckDBPyConnection)
from enum import Enum
from hashlib import sha256

from code_backend.exceptions import *
from code_backend.secondary_methods import url_to_uri
import code_backend.spotify_web_api as spotify


DB_FILE_PATH = os.path.join(os.path.dirname(__file__), "data", "karaoke.duckdb")
if not os.path.exists(DB_FILE_PATH):
    with open(DB_FILE_PATH, "w") as db_file:
        db_file.write("")

CREATE_TABLES_PATH = os.path.join(os.path.dirname(__file__), "data", "create_tables.sql")
ADD_TRACK_PATH = os.path.join(os.path.dirname(__file__), "data", "add_track.sql")

POPULARITY_THRESHOLD = 20

# ANSI Macros
TBOLD = '\033[1m'
TUNDERLINE = '\033[4m'
TEND = '\033[0m'

## Colors
TEXTCOLOR = '\033[0m'
CBLACK = "\x1b[30m"
CRED = "\x1b[31m"
CGREEN = "\x1b[32m"
CSPOGREEN = "\x1b[38;2;30;215;96m"  # Spotify Green
CYELLOW = "\x1b[33m"
CBLUE = "\x1b[34m"
CMAGENTA = "\x1b[35m"
CCYAN = "\x1b[36m"
CWHITE = "\x1b[37m"
CORANGE = "\x1b[38;5;215m"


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
        return sha256(self.track_id.encode("utf-8"))


class QueueMode(Enum):
    """
    Represents different modes for a queue.

    Defines the available modes for a queue, categorizing them based on their
    characteristics or use cases. This can be used to manage and distinguish
    behaviors or settings of various queue-related processes.

    Enumerations:
        - open: Represents an open mode for general-purpose usage.
        - popular: Denotes a mode based on popularity metrics.
        - sanctioned: Indicates a mode for special or authorized usage.
    """
    open = 0
    popular = 1
    sanctioned = 2


class TrackQueue:
    """
    Manages a track queue with different operational modes and time-based stages.

    This class serves as a queue management system for tracks, allowing their addition,
    removal, and duration tracking based on the current queue mode. The queue modes
    can be time-sensitive and can switch among `open`, `popular`, or `sanctioned`,
    each imposing specific constraints on track management.

    :ivar creation_time: The timestamp of the queue creation.
    :type creation_time: int
    :ivar queue: A set containing tracks currently in the queue.
    :type queue: set[Track]
    :ivar duration_left: The cumulative duration (in milliseconds) of all tracks in the queue.
    :type duration_left: int
    :ivar stages: A list of tuples defining queue stages with a time offset and queue mode.
        Example format: [(time_since_beginning, QueueMode)]
    :type stages: list[tuple[int, int]]
    """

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
                if j > len(QueueMode): raise ValueError(f"The stages {stages} contain invalid Queue modes.")
        self.stages = stages if stages else [(0, QueueMode.open), (3, QueueMode.popular), (6, QueueMode.sanctioned)]

    def add_track(self, track: Track):
        """
        Adds a track to the queue based on the current queue mode and track attributes.

        The function allows the addition of tracks to the queue under specific conditions.
        In `QueueMode.open`, any track can be added. In `QueueMode.popular`, only
        tracks with a popularity greater than or equal to the threshold and that are not
        blacklisted can be added. In `QueueMode.sanctioned`, tracks that are not
        blacklisted can be added. If a track is blacklisted and does not meet the
        specified conditions, it will not be added to the queue, and a message will
        be printed indicating that it is blacklisted.

        :param track: The track to be added to the queue.
        :return: None
        """
        match (self.mode, track.popularity >= POPULARITY_THRESHOLD, track.blacklisted):
            case (_, _, True):
                print(f"Track {track.track_name} is blacklisted.")
                return
            case (QueueMode.open, _, _) | (QueueMode.popular, True, False) | (QueueMode.sanctioned, _, False):
                self.queue.add(track)
                self.duration_left += track.track_duration
            case (_, False, _):
                print(f"Track {track.track_name} does not meet the popularity threshold.")
                return
            case _:
                print(f"Unable to add track {track.track_name}.")
                return


    def remove_track(self, track: Track):
        """
        Removes a specified track from the queue if it exists. This function also updates the
        total duration of the remaining tracks in the queue. If the track is not found, it
        outputs a message indicating that the specified track is not in the queue.

        :param track: The track to be removed from the queue. Must be an instance of the Track class.
        :type track: Track
        :return: None
        """
        if track in self.queue:
            self.queue.remove(track)
            self.duration_left -= track.track_duration
        else:
            print(f"Track {track.track_name} not found in queue.")

    def print_time_left(self, remaining_time: bool = False):
        """
        Prints the remaining time or the estimated finish time based on the provided parameters.

        The method outputs either the remaining time formatted as hours, minutes, and seconds,
        or the exact future timestamp when the timer will finish, based on the `remaining_time`
        parameter. The `duration_left` attribute is assumed to represent time remaining in
        milliseconds.

        :param remaining_time: If True, displays the remaining time in hours, minutes, and seconds.
                               If False, displays the future timestamp when the timer finishes.
        :type remaining_time: bool

        :return: The method does not return any value; it directly prints the results.
        :rtype: None
        """
        if remaining_time:
            total_seconds = self.duration_left // 1000
            t = time.gmtime(total_seconds)
            print(time.strftime("Time remaining: %Hh %Mmin %Ss", t))
            return

        future = datetime.now() + timedelta(milliseconds=self.duration_left)
        print("Finished at", future.strftime("%H:%M:%S, %d.%m.%Y"))

    @property
    def mode(self) -> QueueMode:
        """
        Gets the mode of the queue.

        The mode represents the current operational mode of the queue. It can be used
        to determine how the queue behaves or is being utilized during its lifecycle.

        :return: The current mode of the queue
        :rtype: QueueMode
        """
        return self.__mode

    @mode.setter
    def mode(self, new_mode: QueueMode):
        """
        Sets the new mode for the queue.

        This method modifies the current operational mode of the queue by accepting
        a new `QueueMode` and updating the mode property accordingly.

        :param new_mode: The new mode to be set for the queue.
        :type new_mode: QueueMode

        :raises TypeError: If the new mode is not an instance of `QueueMode`.
        """
        if not isinstance(new_mode, QueueMode): raise TypeError("The new mode must be an instance of QueueMode.")
        self.__mode = new_mode


if __name__ == '__main__':
    """"""