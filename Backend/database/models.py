from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Index, JSON
from sqlalchemy.orm import relationship
from geoalchemy2 import Geometry
from datetime import datetime, timezone
from database.connection import Base
from sqlalchemy.sql import func

def utcnow():
    return datetime.now(timezone.utc)

class Region(Base):
    __tablename__ = "regions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String, nullable=True)
    # Using GEOMETRY for flexibility with Polygon and MultiPolygon
    boundary = Column(Geometry(geometry_type='GEOMETRY', srid=4326), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class MarineObservation(Base):
    __tablename__ = "marine_observations"

    id = Column(Integer, primary_key=True, index=True)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=True)
    
    temperature = Column(Float, nullable=True)
    salinity = Column(Float, nullable=True)
    ph = Column(Float, nullable=True)
    dissolved_oxygen = Column(Float, nullable=True)
    chlorophyll = Column(Float, nullable=True)
    wave_height = Column(Float, nullable=True)
    wave_period = Column(Float, nullable=True)
    wind_speed = Column(Float, nullable=True)
    wind_direction = Column(Float, nullable=True)
    current_speed = Column(Float, nullable=True)
    current_direction = Column(Float, nullable=True)
    
    source = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_marine_obs_timestamp", 'timestamp'),
        Index("ix_marine_obs_region_id", 'region_id'),
        Index("ix_marine_obs_source", 'source'),
        Index("ix_marine_obs_region_timestamp", 'region_id', 'timestamp'),
    )

class MonitoringStation(Base):
    __tablename__ = "monitoring_stations"

    id = Column(Integer, primary_key=True, index=True)
    external_station_id = Column(String, nullable=True, index=True)
    name = Column(String, nullable=False)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)
    
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=True)
    
    status = Column(String, nullable=True)
    source = Column(String, nullable=True)
    metadata_ = Column("metadata", JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
class Species(Base):
    __tablename__ = "species"

    id = Column(Integer, primary_key=True, index=True)
    common_name = Column(String, nullable=False, index=True)
    scientific_name = Column(String, nullable=False, unique=True, index=True)
    family = Column(String, nullable=True)
    genus = Column(String, nullable=True)
    description = Column(String, nullable=True)
    habitat = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    source = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SpeciesObservation(Base):
    __tablename__ = "species_observations"

    id = Column(Integer, primary_key=True, index=True)
    species_id = Column(Integer, ForeignKey("species.id"), nullable=False)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=True)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    abundance = Column(Integer, nullable=True)
    source = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_species_obs_timestamp", 'timestamp'),
        Index("ix_species_obs_species_id", 'species_id'),
    )

class SpatialLayer(Base):
    __tablename__ = "spatial_layers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    layer_type = Column(String, nullable=False) # bathymetry, habitat_zones, etc.
    geometry = Column(Geometry(geometry_type='GEOMETRY', srid=4326), nullable=True)
    source = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DatasetSource(Base):
    __tablename__ = "dataset_sources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    source = Column(String, nullable=False)
    url = Column(String, nullable=True)
    description = Column(String, nullable=True)
    format = Column(String, nullable=True)
    dataset_type = Column(String, nullable=True)
    external_identifier = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class DataIngestionRecord(Base):
    __tablename__ = "data_ingestion_records"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    dataset_type = Column(String, nullable=False)
    validation_status = Column(String, nullable=False)
    record_count = Column(Integer, nullable=True)
    column_count = Column(Integer, nullable=True)
    missing_value_summary = Column(JSON, nullable=True)
    geographic_coverage = Column(String, nullable=True)
    time_coverage = Column(String, nullable=True)
    validation_warnings = Column(JSON, nullable=True)
    analysis_summary = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
