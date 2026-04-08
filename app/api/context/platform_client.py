from app.api.strategies.api_connector import ApiPlatform

class PlatformClient:
    """
    Context class to interact with different platform strategies
    following the Strategy design pattern.

    This class acts as the "Context" in the Strategy pattern. It is
    initialized with a specific strategy that implements the `ApiPlatform`
    interface, and delegates operations to that strategy. This allows
    the client code to switch between different platform connectors
    without modifying the context itself.

    Args:
        platform_strategy (ApiPlatform): An implementation of the
            `ApiPlatform` interface that defines how to interact with
            a specific external platform.

    Attributes:
        _platform_strategy (ApiPlatform): The current strategy used
            by the context to perform operations.

    Example:
        >>> from app.api.strategies.uipath_connector import UiPathConnector
        >>> strategy = UiPathConnector(credentials)
        >>> client = PlatformClient(strategy)
        >>> transactions = await client.get_transactions_by_execution()
        >>> print(transactions)
        [{'id': 1, 'status': 'Success'}, {'id': 2, 'status': 'Failed'}]
    """

    def __init__(self, platform_strategy: ApiPlatform):
        self._platform_strategy = platform_strategy

    async def get_transactions_by_execution(self, **kwargs) -> list[dict]|None:
        return await self._platform_strategy.get_transactions_by_execution(**kwargs)