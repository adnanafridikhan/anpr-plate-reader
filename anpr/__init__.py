"""ANPR: read number plates from photos with small pre-trained models (CPU only)."""

from .reader import Plate, PlateReader, annotate

__all__ = ["Plate", "PlateReader", "annotate"]
