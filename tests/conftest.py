from collections.abc import Iterator

import pytest

from fish_session import FishSession


@pytest.fixture(scope="session")
def fish() -> Iterator[FishSession]:
    session = FishSession()
    yield session
    session.close()
