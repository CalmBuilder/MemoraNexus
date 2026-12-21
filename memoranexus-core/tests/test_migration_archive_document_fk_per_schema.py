"""#7692: every tenant schema gets the archive -> documents cascade.

c9a1b2d3e4f5 added ``invalidated_mu_document_fkey`` only if no constraint of that
name existed anywhere in the database, so in schema-per-tenant setups only the
first schema migrated got it. Without it, deleting a document leaves its archived
(invalidated) facts behind: text the user deleted stays in the database.

Raw SQL on purpose: what is under test is a constraint in two named tenant schemas,
which the engine API cannot target without a tenant extension routing to each.
"""

import pytest
from sqlalchemy import Connection, create_engine, text

from memoranexus_api.migrations import run_migrations

pytestmark = pytest.mark.xdist_group("migration-archive-document-fk-pg0")

_SCHEMAS = ("tenant_a", "tenant_b")


def _seed_and_delete(conn: Connection, schema: str) -> int:
    """Archive one fact of a document, delete the document, count archived rows left."""
    s = f'"{schema}".'
    conn.execute(text(f"INSERT INTO {s}banks (bank_id) VALUES ('b')"))
    conn.execute(text(f"INSERT INTO {s}documents (id, bank_id) VALUES ('doc-1', 'b')"))
    conn.execute(
        text(
            f"INSERT INTO {s}invalidated_memory_units (id, bank_id, document_id, text, fact_type) "
            "VALUES (gen_random_uuid(), 'b', 'doc-1', 'secret', 'world')"
        )
    )
    conn.execute(text(f"DELETE FROM {s}documents WHERE id = 'doc-1'"))
    return conn.execute(text(f"SELECT count(*) FROM {s}invalidated_memory_units")).scalar_one()


def test_every_schema_cascades_document_delete_to_archive(fresh_db_url: str) -> None:
    for schema in _SCHEMAS:
        run_migrations(fresh_db_url, schema=schema)

    engine = create_engine(fresh_db_url)
    try:
        with engine.begin() as conn:
            left = {schema: _seed_and_delete(conn, schema) for schema in _SCHEMAS}
    finally:
        engine.dispose()

    assert left == {"tenant_a": 0, "tenant_b": 0}


def test_upgrade_repairs_the_old_schema_without_deleting_orphans(fresh_db_url: str) -> None:
    schema = "tenant_archive_upgrade"
    run_migrations(fresh_db_url, schema=schema)
    engine = create_engine(fresh_db_url)
    try:
        with engine.begin() as conn:
            # Recreate the catalog and orphan state of a tenant that skipped the old FK.
            conn.execute(
                text(f'ALTER TABLE "{schema}".invalidated_memory_units DROP CONSTRAINT invalidated_mu_document_fkey')
            )
            conn.execute(text(f"""UPDATE "{schema}".alembic_version SET version_num = '987888d4c7fa'"""))
            conn.execute(text(f"""INSERT INTO "{schema}".banks (bank_id) VALUES ('legacy')"""))
            conn.execute(
                text(
                    f"""INSERT INTO "{schema}".invalidated_memory_units (id, bank_id, document_id, text, fact_type)
                    VALUES (gen_random_uuid(), 'legacy', 'missing-doc', 'retained orphan', 'world')"""
                )
            )

        run_migrations(fresh_db_url, schema=schema)

        with engine.begin() as conn:
            conn.execute(text(f"""INSERT INTO "{schema}".documents (id, bank_id) VALUES ('doc', 'legacy')"""))
            conn.execute(
                text(
                    f"""INSERT INTO "{schema}".invalidated_memory_units (id, bank_id, document_id, text, fact_type)
                    VALUES (gen_random_uuid(), 'legacy', 'doc', 'to cascade', 'world')"""
                )
            )
            conn.execute(text(f"""DELETE FROM "{schema}".documents WHERE id = 'doc' AND bank_id = 'legacy'"""))
            remaining = conn.execute(text(f'SELECT text FROM "{schema}".invalidated_memory_units')).scalars().all()
            assert remaining == ["retained orphan"]
    finally:
        engine.dispose()
