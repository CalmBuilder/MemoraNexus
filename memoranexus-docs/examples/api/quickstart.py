#!/usr/bin/env python3
"""
Quickstart examples for MemoraNexus API.
Run: python examples/api/quickstart.py
"""
import os
import requests

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:quickstart-full]
from memoranexus_client import MemoraNexus

client = MemoraNexus(base_url="http://localhost:8888")

# Retain: Store information
client.retain(bank_id="my-bank", content="Alice works at Google as a software engineer")

# Recall: Search memories
client.recall(bank_id="my-bank", query="What does Alice do?")

# Reflect: Generate disposition-aware response
client.reflect(bank_id="my-bank", query="Tell me about Alice")
# [/docs:quickstart-full]


# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
requests.delete(f"{MEMORANEXUS_URL}/v1/default/banks/my-bank")

print("quickstart.py: All examples passed")
