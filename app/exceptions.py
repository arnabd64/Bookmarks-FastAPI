class ItemNotFound(Exception):
    def __init__(self, id: int | None = None) -> None:
        self.id = id
