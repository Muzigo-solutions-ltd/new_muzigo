"""
add address model and link profiles

Revision ID: 6b8d4f2e1a3b
Revises: 717f5633ef27
Create Date: 2025-08-18 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '6b8d4f2e1a3b'
down_revision = '717f5633ef27'
branch_labels = None
depends_on = None


def upgrade() -> None:
	op.create_table(
		'addresses',
		sa.Column('id', sa.String(length=36), primary_key=True),
		sa.Column('label', sa.String(length=255), nullable=True),
		sa.Column('formatted', sa.String(length=512), nullable=True),
		sa.Column('country_code', sa.String(length=2), nullable=True),
		sa.Column('region', sa.String(length=128), nullable=True),
		sa.Column('city', sa.String(length=128), nullable=True),
		sa.Column('street', sa.String(length=255), nullable=True),
		sa.Column('postal_code', sa.String(length=32), nullable=True),
		sa.Column('latitude', sa.DECIMAL(10, 6), nullable=True),
		sa.Column('longitude', sa.DECIMAL(10, 6), nullable=True),
		sa.Column('place_id', sa.String(length=128), nullable=True),
		sa.Column('geohash', sa.String(length=32), nullable=True),
		sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP')),
	)
	# BusinessProfile changes
	op.add_column('business_profiles', sa.Column('address_id', sa.String(length=36), nullable=True))
	op.create_foreign_key('fk_business_profiles_address', 'business_profiles', 'addresses', ['address_id'], ['id'])
	# Drop old business address fields
	for col in ['country','region','city','street_address','postal_code','latitude','longitude']:
		with op.batch_alter_table('business_profiles') as batch_op:
			try:
				batch_op.drop_column(col)
			except Exception:
				pass
	# TruckerProfile changes
	op.add_column('trucker_profiles', sa.Column('address_id', sa.String(length=36), nullable=True))
	op.create_foreign_key('fk_trucker_profiles_address', 'trucker_profiles', 'addresses', ['address_id'], ['id'])
	# Drop old trucker address fields
	for col in ['country_of_residence','address']:
		with op.batch_alter_table('trucker_profiles') as batch_op:
			try:
				batch_op.drop_column(col)
			except Exception:
				pass


def downgrade() -> None:
	# Re-add dropped columns (best-effort)
	with op.batch_alter_table('trucker_profiles') as batch_op:
		batch_op.add_column(sa.Column('address', sa.String(length=255), nullable=True))
		batch_op.add_column(sa.Column('country_of_residence', sa.String(length=64), nullable=True))
	with op.batch_alter_table('business_profiles') as batch_op:
		batch_op.add_column(sa.Column('longitude', sa.DECIMAL(10, 6), nullable=True))
		batch_op.add_column(sa.Column('latitude', sa.DECIMAL(10, 6), nullable=True))
		batch_op.add_column(sa.Column('postal_code', sa.String(length=32), nullable=True))
		batch_op.add_column(sa.Column('street_address', sa.String(length=255), nullable=True))
		batch_op.add_column(sa.Column('city', sa.String(length=64), nullable=True))
		batch_op.add_column(sa.Column('region', sa.String(length=64), nullable=True))
		batch_op.add_column(sa.Column('country', sa.String(length=64), nullable=True))
	# Drop FKs and columns
	with op.batch_alter_table('trucker_profiles') as batch_op:
		batch_op.drop_constraint('fk_trucker_profiles_address', type_='foreignkey')
		batch_op.drop_column('address_id')
	with op.batch_alter_table('business_profiles') as batch_op:
		batch_op.drop_constraint('fk_business_profiles_address', type_='foreignkey')
		batch_op.drop_column('address_id')
	# Drop addresses table
	op.drop_table('addresses') 