"""
File containing dataclasses (-> structs) for the karaoke module.
"""

import duckdb
import json
import os
import pickle
import time
import threading

from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from duckdb import (IOException, DuckDBPyConnection)
from enum import Enum

from code_backend.exceptions import *
from code_backend.secondary_methods import (url_to_uri, check_spotify_uri)
import code_backend.spotify_web_api as spotify


DB_FILE_PATH = os.path.join(os.path.dirname(__file__), "data", "karaoke.duckdb")
if not os.path.exists(DB_FILE_PATH):
    with open(DB_FILE_PATH, "w") as db_file:
        db_file.write("")

CREATE_TABLES_PATH = os.path.join(os.path.dirname(__file__), "data", "create_tables.sql")
ADD_TRACK_PATH = os.path.join(os.path.dirname(__file__), "data", "add_track.sql")

POPULARITY_THRESHOLD = 20
ARTIST_BLACKLISTED_THRESHOLD = 5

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


if __name__ == '__main__':
    """"""