# Changelog for KARAOKE

[//]: # (## [kMAJOR.MINOR.Patch] - DD.MM.YYYY - Title)

## [k1.1.0] - 28.12.2025 - Database changes

### backend

#### shared_config.py

- Moved classes to `karaoke_classes.py`

#### duckdb_access.py

- Switch from sqlite styled table to struct-styled table
- Switch from functional to object-oriented methods
- Updated track blacklisting according to artist stats
- Unified SQL query styles

#### karaoke.py

- Added thread for Queue updates

#### karaoke_classes.py

- Moved classes from `shared_config.py`
- Added `Artist` datatype
- Improved functions of `TrackQueue`
- Added load from/save to file functions for the queue

### data

#### create_tables.sql

- Updated `known_tracks` table
- Added `known_artists` table

#### ~~add_track.sql~~

- replaced by in-file query

### other

- Added `__init__.py` file

#### README.md

## [k1.0.0] - 27.12.2025 - Karaoke Init

### backend

#### shared_config.py

- created
- added `Track` datatype
- added `TrackQueue` datatype

#### duckdb_access.py

- created
- added basic functionality

#### karaoke.py

- created

### data

#### create_tables.sql

- created
- added `known_tracks` table

#### add_track.sql

- created
- added query to add a track

### other

#### README.md

- created