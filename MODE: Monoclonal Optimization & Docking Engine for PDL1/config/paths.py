
"""
Path configurations for the project
"""

from pathlib import Path
from .settings import config


class PathManager:
    """Manage all project paths"""
    
    def __init__(self):
        self.config = config
    
    def get_design_path(self, design_name: str, suffix: str = "pdb") -> Path:
        """Get path for designed antibody"""
        return self.config.DESIGNS_DIR / f"{design_name}.{suffix}"
    
    def get_docking_path(self, antibody_name: str, target_name: str = "PDL1") -> Path:
        """Get path for docking results"""
        return self.config.DOCKING_DIR / f"{antibody_name}_{target_name}"
    
    def get_validation_path(self, antibody_name: str) -> Path:
        """Get path for validation results"""
        return self.config.VALIDATION_DIR / f"{antibody_name}_validation.json"
    
    def get_plot_path(self, plot_name: str) -> Path:
        """Get path for plot files"""
        return self.config.PLOTS_DIR / f"{plot_name}.png"
    
    def get_report_path(self, report_name: str) -> Path:
        """Get path for report files"""
        return self.config.REPORTS_DIR / f"{report_name}.md"
    
    def get_template_path(self, template_name: str) -> Path:
        """Get path for template PDB"""
        return self.config.RAW_PDB_DIR / "templates" / f"{template_name}.pdb"
    
    def get_target_path(self, target_name: str = "PDL1") -> Path:
        """Get path for target PDB"""
        return self.config.RAW_PDB_DIR / "targets" / f"{target_name}.pdb"
    
    def get_processed_antibody_path(self, antibody_name: str) -> Path:
        """Get path for processed antibody"""
        return self.config.PROCESSED_DIR / "designed_antibodies" / f"{antibody_name}.pdb"
    
    def get_notebook_path(self, notebook_name: str) -> Path:
        """Get path for notebook"""
        return self.config.BASE_DIR / "notebooks" / f"{notebook_name}.ipynb"
    
    def get_script_path(self, script_name: str) -> Path:
        """Get path for script"""
        return self.config.BASE_DIR / "scripts" / f"{script_name}.py"
    
    def get_results_dir(self, subdir: str = "") -> Path:
        """Get results directory or subdirectory"""
        if subdir:
            return self.config.RESULTS_DIR / subdir
        return self.config.RESULTS_DIR
    
    def get_data_dir(self, subdir: str = "") -> Path:
        """Get data directory or subdirectory"""
        if subdir:
            return self.config.DATA_DIR / subdir
        return self.config.DATA_DIR
    
    def get_src_dir(self, subdir: str = "") -> Path:
        """Get src directory or subdirectory"""
        if subdir:
            return self.config.SRC_DIR / subdir
        return self.config.SRC_DIR
    
    def resolve_reference_path(self, reference_key: str) -> Path:
        """Get path for reference structure by key"""
        if reference_key in self.config.REFERENCE_STRUCTURES:
            return self.config.REFERENCE_STRUCTURES[reference_key]
        raise KeyError(f"Reference structure '{reference_key}' not found. Available: {list(self.config.REFERENCE_STRUCTURES.keys())}")
    
    def check_path_exists(self, path: Path) -> bool:
        """Check if path exists"""
        return path.exists()
    
    def create_if_not_exists(self, path: Path):
        """Create directory if it doesn't exist"""
        if path.is_dir():
            path.mkdir(parents=True, exist_ok=True)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
    
    def list_designs(self) -> list:
        """List all design files"""
        return list(self.config.DESIGNS_DIR.glob("*.pdb"))
    
    def list_validation_results(self) -> list:
        """List all validation result files"""
        return list(self.config.VALIDATION_DIR.glob("*validation.json"))


# Global path manager - AUTOMATICALLY AVAILABLE
paths = PathManager()




