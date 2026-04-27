"""MyAIFingerprint - hosted API SDK for AI perception intelligence.

Official Python SDK for the MyAIFingerprint (MAIF) hosted API at
https://myaifingerprint.com.
"""

from myaifingerprint.client import MAIF, AsyncMAIF
from myaifingerprint.models import (
    AuditResult,
    ConsensusResult,
    Entity,
    Snapshot,
    TimelineEntry,
    Mutation,
)
from myaifingerprint.exceptions import (
    MAIFError,
    AuthenticationError,
    RateLimitError,
    NotFoundError,
    AuditError,
)

__version__ = "0.1.0"
__all__ = [
    "MAIF",
    "AsyncMAIF",
    "AuditResult",
    "ConsensusResult",
    "Entity",
    "Snapshot",
    "TimelineEntry",
    "Mutation",
    "MAIFError",
    "AuthenticationError",
    "RateLimitError",
    "NotFoundError",
    "AuditError",
]
