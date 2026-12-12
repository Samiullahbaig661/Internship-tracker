class InvalidTransition(Exception):
    """A workflow state change that is not allowed from the current state."""
