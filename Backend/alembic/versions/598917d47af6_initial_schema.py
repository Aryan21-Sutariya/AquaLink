"""Initial schema

Revision ID: 598917d47af6
Revises: 
Create Date: 2026-08-08 12:07:52.142618

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import geoalchemy2


# revision identifiers, used by Alembic.
revision: str = '598917d47af6'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # regions
    op.create_table(
        'regions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('boundary', geoalchemy2.types.Geometry(geometry_type='GEOMETRY', srid=4326, from_text='ST_GeomFromEWKT', name='geometry'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_regions_id'), 'regions', ['id'], unique=False)

    # monitoring_stations
    op.create_table(
        'monitoring_stations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('external_station_id', sa.String(), nullable=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('region_id', sa.Integer(), nullable=True),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('location', geoalchemy2.types.Geometry(geometry_type='POINT', srid=4326, from_text='ST_GeomFromEWKT', name='geometry'), nullable=True),
        sa.Column('status', sa.String(), nullable=True),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['region_id'], ['regions.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_monitoring_stations_id'), 'monitoring_stations', ['id'], unique=False)
    op.create_index(op.f('ix_monitoring_stations_external_station_id'), 'monitoring_stations', ['external_station_id'], unique=False)

    # species
    op.create_table(
        'species',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('common_name', sa.String(), nullable=False),
        sa.Column('scientific_name', sa.String(), nullable=False),
        sa.Column('family', sa.String(), nullable=True),
        sa.Column('genus', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('habitat', sa.String(), nullable=True),
        sa.Column('image_url', sa.String(), nullable=True),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_species_id'), 'species', ['id'], unique=False)
    op.create_index(op.f('ix_species_common_name'), 'species', ['common_name'], unique=False)
    op.create_index(op.f('ix_species_scientific_name'), 'species', ['scientific_name'], unique=True)

    # species_observations
    op.create_table(
        'species_observations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('species_id', sa.Integer(), nullable=False),
        sa.Column('region_id', sa.Integer(), nullable=True),
        sa.Column('location', geoalchemy2.types.Geometry(geometry_type='POINT', srid=4326, from_text='ST_GeomFromEWKT', name='geometry'), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('abundance', sa.Integer(), nullable=True),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['region_id'], ['regions.id'], ),
        sa.ForeignKeyConstraint(['species_id'], ['species.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_species_observations_id'), 'species_observations', ['id'], unique=False)
    op.create_index('ix_species_obs_timestamp', 'species_observations', ['timestamp'], unique=False)
    op.create_index('ix_species_obs_species_id', 'species_observations', ['species_id'], unique=False)

    # spatial_layers
    op.create_table(
        'spatial_layers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('layer_type', sa.String(), nullable=False),
        sa.Column('geometry', geoalchemy2.types.Geometry(geometry_type='GEOMETRY', srid=4326, from_text='ST_GeomFromEWKT', name='geometry'), nullable=True),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_spatial_layers_id'), 'spatial_layers', ['id'], unique=False)

    # dataset_sources
    op.create_table(
        'dataset_sources',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(), nullable=False),
        sa.Column('source', sa.String(), nullable=False),
        sa.Column('url', sa.String(), nullable=True),
        sa.Column('description', sa.String(), nullable=True),
        sa.Column('format', sa.String(), nullable=True),
        sa.Column('dataset_type', sa.String(), nullable=True),
        sa.Column('external_identifier', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_dataset_sources_id'), 'dataset_sources', ['id'], unique=False)

    # data_ingestion_records
    op.create_table(
        'data_ingestion_records',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('filename', sa.String(), nullable=False),
        sa.Column('file_type', sa.String(), nullable=False),
        sa.Column('dataset_type', sa.String(), nullable=False),
        sa.Column('validation_status', sa.String(), nullable=False),
        sa.Column('record_count', sa.Integer(), nullable=True),
        sa.Column('column_count', sa.Integer(), nullable=True),
        sa.Column('missing_value_summary', sa.JSON(), nullable=True),
        sa.Column('geographic_coverage', sa.String(), nullable=True),
        sa.Column('time_coverage', sa.String(), nullable=True),
        sa.Column('validation_warnings', sa.JSON(), nullable=True),
        sa.Column('analysis_summary', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_data_ingestion_records_id'), 'data_ingestion_records', ['id'], unique=False)

    # marine_observations
    op.create_table(
        'marine_observations',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('region_id', sa.Integer(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('location', geoalchemy2.types.Geometry(geometry_type='POINT', srid=4326, from_text='ST_GeomFromEWKT', name='geometry'), nullable=True),
        sa.Column('temperature', sa.Float(), nullable=True),
        sa.Column('salinity', sa.Float(), nullable=True),
        sa.Column('ph', sa.Float(), nullable=True),
        sa.Column('dissolved_oxygen', sa.Float(), nullable=True),
        sa.Column('chlorophyll', sa.Float(), nullable=True),
        sa.Column('wave_height', sa.Float(), nullable=True),
        sa.Column('wave_period', sa.Float(), nullable=True),
        sa.Column('wind_speed', sa.Float(), nullable=True),
        sa.Column('wind_direction', sa.Float(), nullable=True),
        sa.Column('current_speed', sa.Float(), nullable=True),
        sa.Column('current_direction', sa.Float(), nullable=True),
        sa.Column('source', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['region_id'], ['regions.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_marine_observations_id'), 'marine_observations', ['id'], unique=False)
    op.create_index('ix_marine_obs_timestamp', 'marine_observations', ['timestamp'], unique=False)
    op.create_index('ix_marine_obs_region_id', 'marine_observations', ['region_id'], unique=False)
    op.create_index('ix_marine_obs_source', 'marine_observations', ['source'], unique=False)
    op.create_index('ix_marine_obs_region_timestamp', 'marine_observations', ['region_id', 'timestamp'], unique=False)

def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('marine_observations')
    op.drop_table('data_ingestion_records')
    op.drop_table('dataset_sources')
    op.drop_table('spatial_layers')
    op.drop_table('species_observations')
    op.drop_table('species')
    op.drop_table('monitoring_stations')
    op.drop_table('regions')
