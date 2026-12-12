class InvalidTransition(Exception):
    """A workflow state change that is not allowed from the current state."""


class DuplicateApplication(InvalidTransition):
    """The student already has an application for this posting."""


class CapacityExceeded(InvalidTransition):
    """All positions of a posting are already filled."""
