CREATE TABLE IF NOT EXISTS known_tracks (
    track_id TEXT PRIMARY KEY,
    track_name TEXT,
    track_uri TEXT,
    track_url TEXT,
    track_duration UINTEGER,
    album_uri TEXT,
    artist_uris TEXT[],
    popularity UINTEGER,
    blacklisted BOOLEAN
);