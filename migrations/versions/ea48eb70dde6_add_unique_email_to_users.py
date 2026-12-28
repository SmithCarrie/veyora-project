"""Add unique email to users

Revision ID: ea48eb70dde6
Revises: 260e2ad733d1
Create Date: 2026-12-28 14:54:02.273898

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'ea48eb70dde6'
down_revision = '260e2ad733d1'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "email",
                sa.String(length=254),
                nullable=False
            )
        )

        batch_op.create_unique_constraint(
            "uq_users_email",
            ["email"]
        )


def downgrade():
    with op.batch_alter_table("users", schema=None) as batch_op:
        batch_op.drop_constraint(
            "uq_users_email",
            type_="unique"
        )

        batch_op.drop_column("email")
