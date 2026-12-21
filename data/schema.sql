CREATE TABLE IF NOT EXISTS general (
    guild_id INTEGER PRIMARY KEY,
    language TEXT DEFAULT 'en'
);

CREATE TABLE IF NOT EXISTS welcome_and_farewell_messages (
    guild_id INTEGER PRIMARY KEY,
    welcome_messages_enabled INTEGER NOT NULL DEFAULT 0,
    welcome_messages_channel_id INTEGER,
    farewell_messages_enabled INTEGER NOT NULL DEFAULT 0,
    farewell_messages_channel_id INTEGER,
    ignore_bots INTEGER NOT NULL DEFAULT 1
);