import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.database.base import Base
from app.database.session import get_db

from app.models.users import User
from app.models.candidate_profile import CandidateProfile

test_Database_URL = ("postgresql+psycopg://postgres:1234@localhost:5432/jobnest_test")

test_engine = create_engine(
    test_Database_URL,
    pool_pre_ping=True
)

TestingSessionLocal = sessionmaker(
    bind= test_engine,
    autoflush = False,
    autocommit = False
)

@pytest.fixture(scope ="session",autouse=True)
def setup_test_database():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def db_session():
    connection = test_engine.connect()
    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint"
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()



@pytest.fixture()
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db,None)

    
