class DomainError(Exception):
    status_code = 400


class EmailAlreadyRegistered(DomainError):
    status_code = 409

    def __init__(self, email: str) -> None:
        super().__init__(f"{email} is already registered")
        self.email = email
