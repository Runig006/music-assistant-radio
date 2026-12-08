from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "radios",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("player_id", sa.String(255), nullable=False, unique=True),
        sa.Column("paused_without_speakers", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    op.create_table(
        "speakers",
        sa.Column("id", sa.String(255), primary_key=True),
        sa.Column("radio_id", sa.Integer(), sa.ForeignKey("radios.id", ondelete="SET NULL"), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("speakers")
    op.drop_table("radios")
