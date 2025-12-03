"""
Configuration settings for MODE project
"""

from pathlib import Path
from datetime import datetime
import json
import os

class MODEConfig:
    """Main configuration class"""
    
    # Project metadata
    PROJECT_NAME = "Monoclonal Optimization & Docking Engine (MODE)"
    VERSION = "1.0.0"
    AUTHOR = "Aishwarya A Depu"
    CREATION_DATE = datetime.now().strftime("%Y-%m-%d")
    
    # Base paths - AUTOMATICALLY SET
    BASE_DIR = Path(__file__).parent.parent.absolute()
    SRC_DIR = BASE_DIR / "src"
    DATA_DIR = BASE_DIR / "data"
    RESULTS_DIR = BASE_DIR / "results"
    
    # Data paths
    RAW_PDB_DIR = DATA_DIR / "raw"
    PROCESSED_DIR = DATA_DIR / "processed"
    DESIGNS_DIR = RESULTS_DIR / "designs"
    DOCKING_DIR = RESULTS_DIR / "docking"
   
   # ADD THESE MISSING ATTRIBUTES:
    VALIDATION_DIR = RESULTS_DIR / "validation"
    PLOTS_DIR = RESULTS_DIR / "plots"
    REPORTS_DIR = RESULTS_DIR / "reports"
    ML_PREDICTIONS_DIR = RESULTS_DIR / "ml_predictions"
    # Reference structures - YOUR PDB FILES
    REFERENCE_STRUCTURES = {
        '5XXY_atezolizumab_fab': Path("/Users/aishwaryaadepu/Downloads/pdb/5XXY_fab_PD-L1_with_atezolizumab.pdb"),
        '5XJ4_durvalumab_scfv': Path("/Users/aishwaryaadepu/Downloads/pdb/5XJ4_durvalumab-scFv_PD-L1.pdb.pdb"),
        '5X8L_atezolizumab_igg': Path("/Users/aishwaryaadepu/Downloads/pdb/5X8L_PD-L1_complex_with_atezolizumab.pdb"),
        '5X8M_durvalumab_igg': Path("/Users/aishwaryaadepu/Downloads/pdb/5X8M_PD‑L1_durvalumab_full_complex.pdb")
    }
    
    # CDR definitions based on Chothia numbering
    CDR_DEFINITIONS = {
        'H1': list(range(26, 33)),    # 26–32
        'H2': list(range(52, 57)),    # 52–56  
        'H3': list(range(95, 103)),   # 95–102
        'L1': list(range(24, 35)),    # 24–34
        'L2': list(range(50, 57)),    # 50–56
        'L3': list(range(89, 98))     # 89–97
    }
    
    # PyRosetta settings
    ROSETTA_FLAGS = [
        "-ex1",
        "-ex2aro", 
        "-use_input_sc",
        "-ignore_unrecognized_res",
        "-detect_disulf false",
        "-mute all"
    ]
    
    # Docking parameters
    DOCKING_PARAMS = {
        'n_cycles': 1000,
        'temp_initial': 100.0,
        'temp_final': 0.1,
        'translation_step': 0.1,
        'rotation_step': 5.0,
        'interface_distance': 8.0,
    }
    
    # Validation parameters
    VALIDATION_PARAMS = {
        'rama_cutoff': 2.0,
        'clash_cutoff': -0.4,
        'packstat_cutoff': 0.6,
        'sasa_cutoff': 0.8,
    }
    
    # ML/DL settings
    ML_SETTINGS = {
        'use_esm': True,
        'esm_model': 'esm2_t12_35M_UR50D',
        'use_embeddings': True,
        'embedding_dim': 1280,
    }
    
    # Visualization settings
    VIS_SETTINGS = {
        'dpi': 300,
        'figsize': (12, 8),
        'color_palette': 'viridis',
        'font_size': 12,
    }
    
    def __init__(self):
        """Initialize and create directories"""
        self.create_directories()
    
    def create_directories(self):
        """Create all required directories"""
        dirs = [
            self.BASE_DIR,
            self.SRC_DIR,
            self.DATA_DIR / "raw" / "templates",
            self.DATA_DIR / "raw" / "targets",
            self.DATA_DIR / "raw" / "references",
            self.DATA_DIR / "processed" / "designed_antibodies",
            self.DATA_DIR / "processed" / "preprocessed",
            self.RESULTS_DIR / "designs",
            self.RESULTS_DIR / "docking",
            self.RESULTS_DIR / "validation",
            self.RESULTS_DIR / "ml_predictions",
            self.RESULTS_DIR / "reports",
            self.RESULTS_DIR / "plots",
        ]
        
        for directory in dirs:
            directory.mkdir(parents=True, exist_ok=True)
    
    def save(self, path=None):
        """Save configuration to JSON file"""
        if path is None:
            path = self.BASE_DIR / "config.json"
        
        config_dict = {
            k: str(v) if isinstance(v, Path) else v 
            for k, v in self.__dict__.items() 
            if not k.startswith('_')
        }
        
        with open(path, 'w') as f:
            json.dump(config_dict, f, indent=2)
    
    @classmethod
    def load(cls, path):
        """Load configuration from JSON file"""
        with open(path, 'r') as f:
            config_dict = json.load(f)
        
        config = cls()
        for key, value in config_dict.items():
            if 'path' in key.lower() or 'dir' in key.lower():
                setattr(config, key, Path(value))
            else:
                setattr(config, key, value)
        
        return config

# Global configuration instance
config = MODEConfig()