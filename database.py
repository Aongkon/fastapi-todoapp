from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

# SQLALCHEMY_DATABASE_URL = 'sqlite:///./todosapp.db' # sqlite er jonno connection...
#  vs code e j todosapp.db ache shey database use korte chaile uporer link ta use korbo

# SQLALCHEMY_DATABASE_URL = 'postgresql://postgres:password@localhost/TodoApplicationDatabase' # postgresql er sathe connection er jonno

# SQLALCHEMY_DATABASE_URL = 'mysql+pymysql://root:password@127.0.0.1:3306/TodoApplicationDatabase' # mysql er sathe connection er jonno ey link use kora hoy


SQLALCHEMY_DATABASE_URL = 'postgresql://postgres.xhalodrxerlmaoooelgt:testaongkon123@aws-1-eu-west-1.pooler.supabase.com:5432/postgres'  # er maddhome online database set kora hoieche


# engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args = {'check_same_thread':False}) sqlite er jonno lagto 
engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autoflush = False, autocommit = False, bind = engine)

Base = declarative_base()


# jokhon ey code golo run dibo tokhoni database ta create hoie jabe