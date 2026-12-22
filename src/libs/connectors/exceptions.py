"""Exceptions raised by the connector layer.

Connectors raise ConnectorException for integration failures (timeout,
auth, malformed response). Exceptions propagate up to the request
decorator stack, which converts them to status dicts.
"""


class ConnectorException(Exception):
    def __init__(self, status: int, message: str = ""):
        super().__init__(message)
        self.status = status
        self.message = message
