class DomainError(Exception):
    """Base for errors the domain raises and the API maps onto a response.

    Keeping the status code here means routes don't have to translate domain
    failures into HTTP by hand — see the handler in `app.main`.
    """

    status_code = 400


class EmailAlreadyRegistered(DomainError):
    status_code = 409

    def __init__(self, email: str) -> None:
        super().__init__(f"{email} is already registered")
        self.email = email
