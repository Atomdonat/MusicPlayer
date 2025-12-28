SELECT COUNT(*) FILTER (WHERE artist.blacklisted)
FROM known_artists
WHERE artist_uri IN (
    'spotify:artist:1zNqDE7qDGCsyzJwohVaoX',
    'spotify:artist:1hJuGCUpefX24GFmss9bjH'
)