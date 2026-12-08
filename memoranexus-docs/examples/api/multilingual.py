#!/usr/bin/env python3
"""
Multilingual examples for MemoraNexus.
Run: python examples/api/multilingual.py
"""

# Guard is outside documentation snippets: these examples may delete fixed resources.
import os as _docs_example_guard_os
import sys as _docs_example_guard_sys
if _docs_example_guard_os.environ.get('MEMORANEXUS_DOCS_DISPOSABLE_SERVER') != '1':
    print('Documentation examples may overwrite or delete data and files. Use a disposable server, database, and working directory; then set MEMORANEXUS_DOCS_DISPOSABLE_SERVER=1.', file=_docs_example_guard_sys.stderr)
    raise SystemExit(2)
import os

MEMORANEXUS_URL = os.getenv("MEMORANEXUS_API_URL", "http://localhost:8888")

# =============================================================================
# Doc Examples
# =============================================================================

# [docs:retain-chinese]
from memoranexus_client import MemoraNexus

memoranexus = MemoraNexus(base_url=MEMORANEXUS_URL)

# Retain Chinese content
memoranexus.retain(
    bank_id="multilingual-user",
    content="""
    张伟是一位资深软件工程师，在腾讯工作了五年。
    他专门研究分布式系统，并领导了公司微服务架构的开发。
    """,
    context="团队概述"
)

# Query in Chinese - get Chinese results
results = memoranexus.recall(
    bank_id="multilingual-user",
    query="告诉我关于张伟的信息"
)

# Facts are returned in Chinese:
# - 张伟是一位资深软件工程师，在腾讯工作了五年
# - 张伟专门研究分布式系统，并领导了公司微服务架构的开发
# [/docs:retain-chinese]


# [docs:retain-japanese]
memoranexus.retain(
    bank_id="multilingual-user",
    content="""
    田中さんはソフトウェアエンジニアで、東京のスタートアップで働いています。
    彼女はPythonとTypeScriptが得意で、毎日コードレビューをしています。
    """,
    context="チームプロフィール"
)

# Query in Japanese
results = memoranexus.recall(
    bank_id="multilingual-user",
    query="田中さんについて教えてください"
)
# [/docs:retain-japanese]


# [docs:reflect-chinese]
# Store facts about team members (in Chinese)
memoranexus.retain(
    bank_id="multilingual-team-eval",
    content="张伟是一位优秀的软件工程师，完成了五个重大项目。他总是按时交付，代码整洁有良好的文档。",
    context="绩效评估"
)

memoranexus.retain(
    bank_id="multilingual-team-eval",
    content="李明最近加入团队。他错过了第一个截止日期，代码有很多bug。",
    context="绩效评估"
)

# Reflect in Chinese
result = memoranexus.reflect(
    bank_id="multilingual-team-eval",
    query="谁是更可靠的工程师？"
)

# Response is in Chinese:
# "我认为张伟更可靠。张伟完成了五个重大项目，按时交付，代码质量高..."
# [/docs:reflect-chinese]


# [docs:mixed-language]
memoranexus.retain(
    bank_id="multilingual-user",
    content="""
    王芳在Google北京办公室工作，她是一名高级产品经理。
    之前她在Microsoft和Amazon工作过。
    她负责管理YouTube在中国市场的推广策略。
    """,
    context="员工资料"
)

# Facts preserve both languages:
# - 王芳在Google北京办公室工作，担任高级产品经理
# - 王芳曾在Microsoft和Amazon工作过
# - 王芳负责管理YouTube在中国市场的推广策略
# [/docs:mixed-language]


# =============================================================================
# Cleanup (not shown in docs)
# =============================================================================
memoranexus.delete_bank("multilingual-user")
memoranexus.delete_bank("multilingual-team-eval")
memoranexus.close()

print("multilingual.py: All examples passed")
