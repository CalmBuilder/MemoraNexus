class MemoraNexusAgentCoreError(Exception):
    """Exception raised when a MemoraNexus memory operation fails inside AgentCore Runtime."""

    pass


class BankResolutionError(MemoraNexusAgentCoreError):
    """Raised when bank ID resolution fails — fails closed to prevent memory leakage."""

    pass
