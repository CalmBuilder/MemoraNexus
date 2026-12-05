"""Supabase Auth tenant extension for the MemoraNexus API server.

Configure the server to load it with::

    MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_supabase_tenant:SupabaseTenantExtension
"""

from memoranexus_ext_supabase_tenant.extension import SupabaseTenantExtension

__all__ = ["SupabaseTenantExtension"]
