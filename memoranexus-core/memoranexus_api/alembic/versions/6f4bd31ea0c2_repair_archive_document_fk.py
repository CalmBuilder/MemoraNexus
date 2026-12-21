"""Repair the document cascade for PostgreSQL tenants migrated before the per-table check.

Revision ID: 6f4bd31ea0c2
Revises: 987888d4c7fa
"""

from collections.abc import Sequence

from alembic import context, op

from memoranexus_api.alembic._dialect import run_for_dialect

revision: str = "6f4bd31ea0c2"
down_revision: str | Sequence[str] | None = "987888d4c7fa"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _pg_upgrade() -> None:
    schema = context.config.get_main_option("target_schema")
    prefix = f"{op.get_bind().dialect.identifier_preparer.quote_identifier(schema)}." if schema else ""
    # An older deployment may already have archives for deleted documents. Add the
    # cascade before validating so those rows remain available for operator review.
    op.execute(
        f"""
        DO $$ BEGIN
            BEGIN
                ALTER TABLE {prefix}invalidated_memory_units
                    ADD CONSTRAINT invalidated_mu_document_fkey
                    FOREIGN KEY (document_id, bank_id)
                    REFERENCES {prefix}documents (id, bank_id) ON DELETE CASCADE NOT VALID;
            EXCEPTION WHEN duplicate_object THEN
                RETURN;
            END;
            BEGIN
                ALTER TABLE {prefix}invalidated_memory_units
                    VALIDATE CONSTRAINT invalidated_mu_document_fkey;
            EXCEPTION WHEN foreign_key_violation THEN
                RAISE WARNING 'Archived memories with previously deleted documents were preserved';
            END;
        END $$;
        """
    )


def upgrade() -> None:
    # This repair targets the PostgreSQL migration that skipped some tenant schemas.
    run_for_dialect(pg=_pg_upgrade)


def downgrade() -> None:
    # The previous revision already expects this cascade on newly created tenants.
    run_for_dialect()
