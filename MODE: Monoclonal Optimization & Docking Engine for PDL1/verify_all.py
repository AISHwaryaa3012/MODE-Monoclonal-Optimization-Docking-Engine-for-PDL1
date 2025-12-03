#!/usr/bin/env python3
"""
Complete system verification for MODE
"""

import sys
import json
from pathlib import Path
import importlib
import subprocess
from datetime import datetime

class MODEVerifier:
    """Comprehensive system verification"""
    
    def __init__(self):
        self.results = {}
        self.project_root = Path(__file__).parent
        self.timestamp = datetime.now().isoformat()
    
    def verify_python_environment(self):
        """Verify Python environment"""
        print("🔍 Python Environment:")
        
        # Version
        version = sys.version_info
        self.results['python_version'] = f"{version.major}.{version.minor}.{version.micro}"
        
        # Paths
        self.results['python_path'] = sys.executable
        self.results['project_root'] = str(self.project_root)
        
        print(f"  Python: {self.results['python_version']}")
        print(f"  Path: {self.results['python_path']}")
        print(f"  Project: {self.results['project_root']}")
        
        return version.major == 3 and version.minor >= 8
    
    def verify_directory_structure(self):
        """Verify complete directory structure"""
        print("\n📁 Directory Structure:")
        
        required = {
            "config": ["settings.py", "paths.py", "__init__.py"],
            "data/raw/templates": [],
            "data/raw/targets": [],
            "data/raw/references": [],
            "data/processed": [],
            "data/external": [],
            "src/core": ["antibody_designer.py", "validation_engine.py"],
            "src/docking": [],
            "src/ml_models": [],
            "src/analysis": [],
            "src/utils": [],
            "src/workflows": [],
            "scripts": ["run_pipeline.py", "validate_antibody.py"],
            "notebooks": [],
            "results/designs": [],
            "results/validation": [],
            "results/reports": [],
            "results/plots": [],
            "tests": []
        }
        
        all_ok = True
        for dir_path, files in required.items():
            path = self.project_root / dir_path
            
            if path.exists():
                print(f"  ✅ {dir_path}/")
                
                # Check required files
                for file in files:
                    file_path = path / file
                    if file_path.exists():
                        print(f"     ✅ {file}")
                    else:
                        print(f"     ❌ {file} (missing)")
                        all_ok = False
            else:
                print(f"  ❌ {dir_path}/ (missing)")
                all_ok = False
        
        self.results['directory_structure'] = all_ok
        return all_ok
    
    def verify_dependencies(self):
        """Verify all dependencies"""
        print("\n📦 Dependencies:")
        
        dependencies = {
            "Core": ["numpy", "pandas", "matplotlib", "scipy", "biopython"],
            "ML": ["torch", "transformers", "sklearn"],
            "Structure": ["mdtraj", "prody"],
            "Utils": ["tqdm", "pyyaml", "loguru"]
        }
        
        all_ok = True
        for category, modules in dependencies.items():
            print(f"  {category}:")
            for module in modules:
                try:
                    importlib.import_module(module)
                    print(f"    ✅ {module}")
                except ImportError:
                    print(f"    ❌ {module}")
                    all_ok = False
        
        # Try PyRosetta separately
        print("  PyRosetta:")
        try:
            import pyrosetta
            from pyrosetta import init
            init("-mute all")
            print("    ✅ pyrosetta")
        except:
            print("    ⚠️  pyrosetta (optional for design)")
            # PyRosetta is optional for verification
        
        self.results['dependencies'] = all_ok
        return all_ok
    
    def verify_configuration(self):
        """Verify configuration files"""
        print("\n⚙️  Configuration:")
        
        try:
            # Add project root to path
            sys.path.insert(0, str(self.project_root))
            
            from config import config, paths
            
            print(f"  ✅ config module loaded")
            print(f"  Project: {config.PROJECT_NAME}")
            print(f"  Version: {config.VERSION}")
            
            # Check paths
            for key in ['PROJECT_ROOT', 'DATA_DIR', 'RESULTS_DIR']:
                if hasattr(paths, key):
                    path = getattr(paths, key)
                    if isinstance(path, Path) and path.exists():
                        print(f"  ✅ {key}: {path}")
                    else:
                        print(f"  ⚠️  {key}: {path} (doesn't exist)")
            
            self.results['config'] = True
            return True
            
        except Exception as e:
            print(f"  ❌ Configuration error: {e}")
            self.results['config'] = False
            return False
    
    def verify_data_files(self):
        """Verify data files"""
        print("\n💾 Data Files:")
        
        try:
            from config import paths
            
            data_dir = paths.DATA_DIR
            templates_dir = data_dir / "raw" / "templates"
            
            if templates_dir.exists():
                pdb_files = list(templates_dir.glob("*.pdb"))
                print(f"  Found {len(pdb_files)} PDB templates")
                
                for pdb in pdb_files[:3]:  # Show first 3
                    print(f"    📄 {pdb.name}")
                
                if len(pdb_files) > 3:
                    print(f"    ... and {len(pdb_files) - 3} more")
                
                self.results['data_files'] = len(pdb_files) > 0
                return len(pdb_files) > 0
            else:
                print("  ⚠️  templates directory not found")
                self.results['data_files'] = False
                return False
                
        except Exception as e:
            print(f"  ❌ Data verification error: {e}")
            self.results['data_files'] = False
            return False
    
    def verify_results_structure(self):
        """Verify results directory structure"""
        print("\n📊 Results Structure:")
        
        from config import paths
        
        results_dir = paths.RESULTS_DIR
        required_subdirs = ["designs", "validation", "reports", "plots", "docking", "ml_predictions"]
        
        all_ok = True
        for subdir in required_subdirs:
            path = results_dir / subdir
            if path.exists():
                print(f"  ✅ {subdir}/")
            else:
                print(f"  ⚠️  {subdir}/ (creating)")
                path.mkdir(parents=True, exist_ok=True)
                all_ok = False
        
        self.results['results_structure'] = all_ok
        return all_ok
    
    def run_all_checks(self):
        """Run all verification checks"""
        print("="*60)
        print("MODE: COMPLETE SYSTEM VERIFICATION")
        print("="*60)
        
        checks = [
            ("Python Environment", self.verify_python_environment),
            ("Directory Structure", self.verify_directory_structure),
            ("Dependencies", self.verify_dependencies),
            ("Configuration", self.verify_configuration),
            ("Data Files", self.verify_data_files),
            ("Results Structure", self.verify_results_structure)
        ]
        
        results = {}
        for name, check_func in checks:
            print(f"\n[{name.upper()}]")
            try:
                results[name] = check_func()
            except Exception as e:
                print(f"  ❌ Check failed: {e}")
                results[name] = False
        
        # Summary
        print("\n" + "="*60)
        print("VERIFICATION SUMMARY")
        print("="*60)
        
        all_passed = all(results.values())
        for name, passed in results.items():
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"  {name:25} {status}")
        
        # Save results
        self.save_results(all_passed, results)
        
        return all_passed
    
    def save_results(self, all_passed, results):
        """Save verification results"""
        output = {
            'timestamp': self.timestamp,
            'all_passed': all_passed,
            'results': results,
            'python_version': self.results.get('python_version'),
            'project_root': self.results.get('project_root')
        }
        
        results_dir = self.project_root / "results"
        results_dir.mkdir(exist_ok=True)
        
        output_file = results_dir / "system_verification.json"
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n📄 Results saved to: {output_file}")
        
        if all_passed:
            print("\n🎉 SYSTEM VERIFICATION COMPLETE - ALL CHECKS PASSED!")
            print("You can now run: python scripts/run_pipeline.py")
        else:
            print("\n⚠️  SOME CHECKS FAILED")
            print("Please fix the issues above before running MODE.")

def main():
    """Main function"""
    verifier = MODEVerifier()
    success = verifier.run_all_checks()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())