CREATE TABLE IF NOT EXISTS known_tracks (
    track_uri TEXT PRIMARY KEY,
    track STRUCT(
        track_id TEXT,
        track_name TEXT,
        track_uri TEXT,
        track_url TEXT,
        track_duration UINTEGER,
        album_uri TEXT,
        artist_uris TEXT[],
        popularity UINTEGER,
        blacklisted BOOLEAN
    )
);

CREATE TABLE IF NOT EXISTS known_artists (
    artist_uri TEXT PRIMARY KEY,
    artist STRUCT(
        artist_uri TEXT,
        popularity DOUBLE,
        blacklisted BOOLEAN
    )
);