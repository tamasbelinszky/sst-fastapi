from app.core.errors import EmailAlreadyRegistered
from app.core.user.models import User

# Stands in for a database. Lambda reuses warm containers, so this survives
# between invocations on one instance but not across them — which is exactly
# why a real app reaches for DynamoDB here.
_registered: set[str] = set()


def register(user: User) -> User:
    if user.email in _registered:
        raise EmailAlreadyRegistered(user.email)

    _registered.add(user.email)
    return user
