# Modified Telegram File Sharing Bot

This is a modified version of the [Lullaby330/model](https://github.com/Lullaby330/model/) repository, adding dynamic configuration features for administrators and support for both MongoDB and PostgreSQL databases.

## New Features

### 1. Dual Database Support

The bot now supports both MongoDB and PostgreSQL databases. You can choose which database to use by setting the `DATABASE_URL` environment variable:

*   **MongoDB**: Use a connection string starting with `mongodb+srv://` or `mongodb://`
*   **PostgreSQL**: Use a connection string starting with `postgres://` or `postgresql://`

Example PostgreSQL connection string:
```
postgres://avnadmin:AVNS_ISASKsPTuH5Qas6wj66@pg-3e2fe3d7-lullaby-ea3b.j.aivencloud.com:17332/defaultdb?sslmode=require
```

### 2. Dynamic Configuration via Database

Administrators (specifically the owner) can now change critical bot settings directly through Telegram commands, with changes saved to the database. This eliminates the need to restart the bot or modify environment variables for these settings.

The following settings can be changed dynamically:
*   **Database Channel ID (`CHANNEL_ID`)**: The channel where the bot stores files.
*   **Force Subscribe Channel ID (`FORCE_SUB_CHANNEL`)**: The channel/group users must join to use the bot.
*   **Admin List (`ADMINS`)**: Users who can manage the bot (generate links, broadcast, etc.).

### 3. Admin Management Commands

New commands have been added for the bot owner to manage admins and core settings:

*   `/settings`: View current bot configuration (DB channel, force sub channel, number of admins).
*   `/admins`: List all current bot administrators.
*   `/addadmin <user_id>`: Add a new administrator. You can also reply to a user's message with this command.
*   `/deladmin <user_id>`: Remove an administrator. You can also reply to a user's message with this command. The owner cannot be removed.
*   `/setdbchannel <channel_id>`: Change the database channel. The bot must be an admin in the new channel.
*   `/setforcesub <channel_id|0>`: Change the force subscribe channel. Use `0` to disable it. The bot must be an admin in the new channel with "Invite Users via Link" permission.

## How It Works

The `config.py` file determines which database type to use based on the `DATABASE_URL` environment variable. The `database/database.py` and `settings.py` files contain implementations for both MongoDB and PostgreSQL.

The `helper_func.py`, `bot.py`, and various plugin files (`start.py`, `channel_post.py`, `link_generator.py`, `useless.py`) have been updated to use the dynamic `settings` object instead of the static values from `config.py`.

## Setup

1.  **Fork/Clone the Repository**: Get this modified code.
2.  **Set Environment Variables**: You still need to set the basic variables in `config.py` or as environment variables on your hosting platform:
    *   `TG_BOT_TOKEN`
    *   `APP_ID`
    *   `API_HASH`
    *   `OWNER_ID`
    *   `DATABASE_URL` (MongoDB or PostgreSQL connection string)
    *   `DATABASE_NAME` (only needed for MongoDB)
    *   `CHANNEL_ID` (Initial DB channel, will be stored in DB after first run)
    *   `FORCE_SUB_CHANNEL` (Initial force sub channel, 0 to disable initially)
    *   `ADMINS` (Initial space-separated list of admin IDs, will be stored in DB)
3.  **Deploy**: Run the bot using `python3 main.py` or deploy using Docker/Heroku/Railway/Koyeb as per the original instructions.

Once the bot is running, the owner can use the new commands to configure the bot dynamically.

## Important Note

Changing the `CHANNEL_ID` (database channel) will invalidate existing links generated from the old channel. Users will need new links to access files.

## Credits

Based on the original work by [CodeXBotz](https://github.com/CodeXBotz/File-Sharing-Bot) and modified by Lullaby330. Dynamic features added to allow admin management via Telegram commands, and dual database support added for flexibility.
