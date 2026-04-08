from abc import ABC, abstractmethod

class ApiPlatform(ABC):
    """Abstract class for API platforms."""

    token: str = None

    @abstractmethod
    def _get_token(self, credentials: dict) -> str:
        """Method for authenticating with the API."""
        pass

    @abstractmethod
    def get_transactions_by_execution(self) -> list[dict]|None:
        """Method for sending requests to the API."""
        pass
