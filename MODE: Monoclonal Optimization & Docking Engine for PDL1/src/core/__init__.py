"""
MODE Core Module - Antibody Design and Validation
"""

try:
    from .antibody_designer import MODEAntibodyDesigner
except ImportError:
    from .antibody_designer_fixed import MODEAntibodyDesigner

from .epitope_designer import MODEEpitopeDesigner
from .validation_engine import MODEValidationEngine

__all__ = ['MODEAntibodyDesigner', 'MODEEpitopeDesigner', 'MODEValidationEngine']
