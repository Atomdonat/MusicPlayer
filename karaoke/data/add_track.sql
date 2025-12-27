INSERT OR IGNORE INTO known_tracks (
    track_id,
    track_name,
    track_uri,
    track_url,
    track_duration,
    album_uri,
    artist_uris,
    popularity,
    blacklisted
) VALUES ($track_id, $track_name, $track_uri, $track_url, $track_duration, $album_uri, $artist_uris, $popularity, $blacklisted);