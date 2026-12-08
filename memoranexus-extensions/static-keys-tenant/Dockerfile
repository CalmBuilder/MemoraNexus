# A MemoraNexus image with the static-keys tenant extension in it.
#
# Extensions are not bundled with the server and are not published to PyPI:
# you ship one by copying it into an image built on top of MemoraNexus.
#
# Build from the repository root so the extension sources are in context:
#   docker build -f memoranexus-extensions/static-keys-tenant/Dockerfile \
#     -t memoranexus-with-static-keys .
#
# Run:
#   docker run -p 8888:8888 \
#     -e MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_static_keys_tenant:StaticKeysTenantExtension \
#     -e MEMORANEXUS_API_TENANT_USERS=user1:key1,user2:key2 \
#     memoranexus-with-static-keys
#
# Override the base with `--build-arg MEMORANEXUS_IMAGE=...:latest-slim` if you
# don't need the bundled local embedding/reranking models.
ARG MEMORANEXUS_IMAGE
FROM ${MEMORANEXUS_IMAGE}

# The static-keys extension has no third-party dependencies beyond the server
# itself — nothing to pip install here.

# Put the extension on the server's import path. /app/extensions is ours — the
# image does not use it — so this cannot shadow anything the server ships.
COPY memoranexus-extensions/static-keys-tenant/memoranexus_ext_static_keys_tenant \
     /app/extensions/memoranexus_ext_static_keys_tenant
ENV PYTHONPATH=/app/extensions

# Fail the build, rather than the first authenticated request, if the extension
# is not importable from the interpreter the server actually runs.
RUN /app/api/.venv/bin/python -c "import memoranexus_ext_static_keys_tenant"
