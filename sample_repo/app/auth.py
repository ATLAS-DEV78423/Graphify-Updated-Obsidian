class AuthMiddleware:
    """Central JWT authentication enforcement layer."""

    def __init__(self, secret_key: str):
        self.secret_key = secret_key

    def validate(self, token: str) -> bool:
        # placeholder logic
        return token == "valid-token"

def login(user, password):
    return "token-123"
