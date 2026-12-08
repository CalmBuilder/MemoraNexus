#!/usr/bin/env python3
"""
Quickstart examples for MemoraNexus API.
Run: python examples/api/quickstart.py
"""
# =============================================================================
# Doc Examples
# =============================================================================

# [docs:quickstart-full]
import os
import uuid

from memoranexus_client import MemoraNexus

api_url = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")
bank_id = f"quickstart-python-{uuid.uuid4().hex}"
print(f"Example bank: {bank_id}")
client = MemoraNexus(base_url=api_url, api_key=os.getenv("MEMORANEXUS_API_KEY"))
client.create_bank(bank_id=bank_id, name="Quickstart example")

# Retain: Store information
client.retain(bank_id=bank_id, content="Alice works at Google as a software engineer")

# Recall: Search memories
client.recall(bank_id=bank_id, query="What does Alice do?")

# Reflect: Generate disposition-aware response
client.reflect(bank_id=bank_id, query="Tell me about Alice")
client.close()
# [/docs:quickstart-full]


print(f"quickstart.py: All examples passed; example bank: {bank_id}")
