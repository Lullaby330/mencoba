import os
from config import DB_URI, DB_NAME, OWNER_ID, DB_TYPE
from config import ADMINS as ENV_ADMINS
from config import FORCE_SUB_CHANNEL as ENV_FSUB
from config import CHANNEL_ID as ENV_CHANNEL

if DB_TYPE == "postgres":
    # PostgreSQL implementation
    from sqlalchemy import create_engine, Column, Integer, String, ARRAY, MetaData, Table
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import scoped_session, sessionmaker

    engine = create_engine(DB_URI)
    Base = declarative_base()

    class Settings(Base):
        __tablename__ = 'settings'
        id = Column(Integer, primary_key=True)
        force_sub = Column(Integer)
        channel_id = Column(Integer)
        admins = Column(ARRAY(Integer))

        def __init__(self, id=1, force_sub=None, channel_id=None, admins=None):
            self.id = id
            self.force_sub = force_sub
            self.channel_id = channel_id
            self.admins = admins

    Base.metadata.create_all(engine)
    Session = scoped_session(sessionmaker(bind=engine))

    class _Settings:
        def __init__(self):
            setting = Session.query(Settings).filter(Settings.id == 1).first()
            if not setting:
                setting = Settings(id=1, force_sub=ENV_FSUB, channel_id=ENV_CHANNEL, admins=list(ENV_ADMINS))
                Session.add(setting)
                Session.commit()

            self.force_sub = setting.force_sub if setting.force_sub is not None else ENV_FSUB
            self.channel_id = setting.channel_id if setting.channel_id is not None else ENV_CHANNEL
            self.admins = set(setting.admins if setting.admins else []) | {OWNER_ID}

        def _save(self, **fields):
            setting = Session.query(Settings).filter(Settings.id == 1).first()
            for key, value in fields.items():
                setattr(setting, key, value)
            Session.commit()

        def set_force_sub(self, cid: int):
            self.force_sub = cid
            self._save(force_sub=cid)

        def set_channel(self, cid: int):
            self.channel_id = cid
            self._save(channel_id=cid)

        def add_admin(self, uid: int):
            self.admins.add(uid)
            self._save(admins=list(self.admins))

        def del_admin(self, uid: int) -> bool:
            if uid == OWNER_ID or uid not in self.admins:
                return False
            self.admins.discard(uid)
            self._save(admins=list(self.admins))
            return True

else:
    # MongoDB implementation (original)
    import pymongo

    _col = pymongo.MongoClient(DB_URI)[DB_NAME]["settings"]

    class _Settings:
        def __init__(self):
            doc = _col.find_one({"_id": "main"}) or {}
            self.force_sub = doc.get("force_sub", ENV_FSUB)
            self.channel_id = doc.get("channel_id", ENV_CHANNEL)
            self.admins = set(doc.get("admins", ENV_ADMINS)) | {OWNER_ID}

        def _save(self, **fields):
            _col.update_one({"_id": "main"}, {"$set": fields}, upsert=True)

        def set_force_sub(self, cid: int):
            self.force_sub = cid
            self._save(force_sub=cid)

        def set_channel(self, cid: int):
            self.channel_id = cid
            self._save(channel_id=cid)

        def add_admin(self, uid: int):
            self.admins.add(uid)
            self._save(admins=list(self.admins))

        def del_admin(self, uid: int) -> bool:
            if uid == OWNER_ID or uid not in self.admins:
                return False
            self.admins.discard(uid)
            self._save(admins=list(self.admins))
            return True

from pyrogram import filters

settings = _Settings()

async def _is_admin(_, __, m):
    return bool(m.from_user) and m.from_user.id in settings.admins

async def _is_db_channel(_, __, m):
    return bool(m.chat) and m.chat.id == settings.channel_id

admin_filter = filters.create(_is_admin)          # replaces filters.user(ADMINS)
db_channel_filter = filters.create(_is_db_channel)  # replaces filters.chat(CHANNEL_ID)
