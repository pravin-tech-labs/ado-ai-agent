
from dataclasses import dataclass


@dataclass
class PullRequestContent:
    """
    Represents AI-generated pull request content.
    """

    title: str
    description: str
