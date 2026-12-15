import os
from config import DB_URI, DB_NAME, DB_TYPE

if DB_TYPE == "postgres":
    # PostgreSQL implementation
    from sqlalchemy import create_engine, Column, Integer, MetaData, Table
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import scoped_session, sessionmaker

    engine = create_engine(DB_URI)
    Base = declarative_base()

    class User(Base):
        __tablename__ = 'users'
        user_id = Column(Integer, primary_key=True)

        def __init__(self, user_id):
            self.user_id = user_id

    Base.metadata.create_all(engine)
    Session = scoped_session(sessionmaker(bind=engine))

    async def present_user(user_id: int):
        return Session.query(User).filter(User.user_id == user_id).first() is not None

    async def add_user(user_id: int):
        new_user = User(user_id)
        Session.add(new_user)
        Session.commit()

    async def full_userbase():
        users = Session.query(User).all()
        return [user.user_id for user in users]

    async def del_user(user_id: int):
        Session.query(User).filter(User.user_id == user_id).delete()
        Session.commit()

else:
    # MongoDB implementation (original)
    import pymongo

    dbclient = pymongo.MongoClient(DB_URI)
    database = dbclient[DB_NAME]
    user_data = database['users']

    async def present_user(user_id : int):
        found = user_data.find_one({'_id': user_id})
        if found:
            return True
        else:
            return False

    async def add_user(user_id: int):
        user_data.insert_one({'_id': user_id})
        return

    async def full_userbase():
        user_docs = user_data.find()
        user_ids = []
        for doc in user_docs:
            user_ids.append(doc['_id'])
        return user_ids

    async def del_user(user_id: int):
        user_data.delete_one({'_id': user_id})
        return
