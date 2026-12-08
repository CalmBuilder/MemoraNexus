# A MemoraNexus image with the Supabase tenant extension in it.
#
# Extensions are not bundled with the server and are not published to PyPI:
# you ship one by copying it into an image built on top of MemoraNexus.
#
# Build from the repository root so the extension sources are in context:
#   docker build -f memoranexus-extensions/supabase-tenant/Dockerfile \
#     -t memoranexus-with-supabase .
#
# Run:
#   docker run -p 8888:8888 \
#     -e MEMORANEXUS_API_TENANT_EXTENSION=memoranexus_ext_supabase_tenant:SupabaseTenantExtension \
#     -e MEMORANEXUS_API_TENANT_SUPABASE_URL=https://xxx.supabase.co \
#     memoranexus-with-supabase
#
# Override the base with `--build-arg MEMORANEXUS_IMAGE=...:latest-slim` if you
# don't need the bundled local embedding/reranking models.
ARG MEMORANEXUS_IMAGE
FROM ${MEMORANEXUS_IMAGE}

# Install into the server's virtualenv explicitly. It was created by `uv sync`
# and ships no `pip` of its own, so a bare `pip install` would land in user
# site-packages and be invisible to the running server.
RUN uv pip install --python /app/api/.venv/bin/python --no-cache \
      'PyJWT[crypto]>=2.12.0' \
      'aiohttp>=3.14.3'

# Put the extension on the server's import path. /app/extensions is ours — the
# image does not use it — so this cannot shadow anything the server ships.
COPY memoranexus-extensions/supabase-tenant/memoranexus_ext_supabase_tenant \
     /app/extensions/memoranexus_ext_supabase_tenant
ENV PYTHONPATH=/app/extensions

# Fail the build, rather than the first authenticated request, if the extension
# is not importable from the interpreter the server actually runs.
RUN /app/api/.venv/bin/python -c "import memoranexus_ext_supabase_tenant"
