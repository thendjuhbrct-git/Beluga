CREATE TABLE IF NOT EXISTS general (
    guild_id INTEGER PRIMARY KEY,
    language TEXT DEFAULT 'en'
);

CREATE TABLE IF NOT EXISTS welcome_messages (
    guild_id INTEGER PRIMARY KEY,
    enabled INTEGER NOT NULL DEFAULT 0,
    channel_id INTEGER,
    ignore_bots INTEGER NOT NULL DEFAULT 1,
    title TEXT NOT NULL DEFAULT 'Welcome to the newcomer !',
    subtitle TEXT NOT NULL DEFAULT 'Welcome to the server, $user_mention We are delighted to have you with us.',
    footer TEXT NOT NULL DEFAULT 'We are now $server_member_count on the server'
);

CREATE TABLE IF NOT EXISTS farewell_messages (
    guild_id INTEGER PRIMARY KEY,
    enabled INTEGER NOT NULL DEFAULT 0,
    channel_id INTEGER,
    ignore_bots INTEGER NOT NULL DEFAULT 1,
    title TEXT NOT NULL DEFAULT 'Goodbye, $user_display_name!',
    subtitle TEXT NOT NULL DEFAULT '$user_display_name has left $server_name. We wish them all the best.',
    footer TEXT NOT NULL DEFAULT 'There are now $server_member_count of us on the server'
);

CREATE TABLE IF NOT EXISTS partnership (
    guild_id INTEGER PRIMARY KEY,
    enabled INTEGER NOT NULL DEFAULT 0,
    channel_id INTEGER,
    ping_role_id INTEGER
);

CREATE TABLE IF NOT EXISTS confession (
    guild_id INTEGER PRIMARY KEY,
    enabled INTEGER NOT NULL DEFAULT 0,
    channel_id INTEGER
);

CREATE TABLE IF NOT EXISTS counting (
    guild_id INTEGER PRIMARY KEY,
    enabled INTEGER NOT NULL DEFAULT 0,
    channel_id INTEGER,
    checkpoint_interval INTEGER NOT NULL DEFAULT 0,
    last_number INTEGER NOT NULL DEFAULT 0,
    last_user_id INTEGER
);
