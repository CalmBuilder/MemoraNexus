"""Static-keys tenant extension for the MemoraNexus API server.

Configure the server to load it with::

    MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_static_keys_tenant:StaticKeysTenantExtension
"""

from memoranexus_ext_static_keys_tenant.extension import StaticKeysTenantExtension

__all__ = ["StaticKeysTenantExtension"]
