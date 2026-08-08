from app.core.errors import EmailAlreadyRegistered
from app.core.user.models import User

_registered: set[str] = set()


def register(user: User) -> User:
    if user.email in _registered:
        raise EmailAlreadyRegistered(user.email)

    _registered.add(user.email)
    return user
