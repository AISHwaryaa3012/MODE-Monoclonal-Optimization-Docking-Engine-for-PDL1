"""
File handling utilities for MODE project
"""

import json
import pickle
import yaml
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import paths

class FileHandler:
    """Handles file operations for MODE project"""
    
    @staticmethod
    def ensure_directory(path: Union[str, Path]) -> Path:
        """Ensure directory exists, create if not"""
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def list_files(directory: Union[str, Path], 
                  pattern: str = "*",
                  recursive: bool = False) -> List[Path]:
        """List files in directory with pattern"""
        directory = Path(directory)
        
        if not directory.exists():
            return []
        
        if recursive:
            return list(directory.rglob(pattern))
        else:
            return list(directory.glob(pattern))
    
    @staticmethod
    def read_json(filepath: Union[str, Path]) -> Any:
        """Read JSON file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"JSON file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            return json.load(f)
    
    @staticmethod
    def write_json(data: Any, filepath: Union[str, Path], 
                  indent: int = 2) -> Path:
        """Write data to JSON file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=indent)
        
        return filepath
    
    @staticmethod
    def read_yaml(filepath: Union[str, Path]) -> Any:
        """Read YAML file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"YAML file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            return yaml.safe_load(f)
    
    @staticmethod
    def write_yaml(data: Any, filepath: Union[str, Path]) -> Path:
        """Write data to YAML file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            yaml.dump(data, f, default_flow_style=False)
        
        return filepath
    
    @staticmethod
    def read_pickle(filepath: Union[str, Path]) -> Any:
        """Read pickle file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Pickle file not found: {filepath}")
        
        with open(filepath, 'rb') as f:
            return pickle.load(f)
    
    @staticmethod
    def write_pickle(data: Any, filepath: Union[str, Path]) -> Path:
        """Write data to pickle file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(data, f)
        
        return filepath
    
    @staticmethod
    def read_text(filepath: Union[str, Path]) -> str:
        """Read text file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Text file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            return f.read()
    
    @staticmethod
    def write_text(text: str, filepath: Union[str, Path]) -> Path:
        """Write text to file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w') as f:
            f.write(text)
        
        return filepath
    
    @staticmethod
    def append_text(text: str, filepath: Union[str, Path]) -> Path:
        """Append text to file"""
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'a') as f:
            f.write(text)
        
        return filepath
    
    @staticmethod
    def get_file_info(filepath: Union[str, Path]) -> Dict:
        """Get file information"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        stat = filepath.stat()
        
        return {
            'path': str(filepath),
            'name': filepath.name,
            'stem': filepath.stem,
            'suffix': filepath.suffix,
            'size_bytes': stat.st_size,
            'size_mb': stat.st_size / (1024 * 1024),
            'created': stat.st_ctime,
            'modified': stat.st_mtime,
            'accessed': stat.st_atime
        }
    
    @staticmethod
    def copy_file(src: Union[str, Path], 
                 dst: Union[str, Path],
                 overwrite: bool = True) -> Path:
        """Copy file from source to destination"""
        import shutil
        
        src = Path(src)
        dst = Path(dst)
        
        if not src.exists():
            raise FileNotFoundError(f"Source file not found: {src}")
        
        dst.parent.mkdir(parents=True, exist_ok=True)
        
        if dst.exists() and not overwrite:
            raise FileExistsError(f"Destination file exists: {dst}")
        
        shutil.copy2(src, dst)
        return dst
    
    @staticmethod
    def move_file(src: Union[str, Path], 
                 dst: Union[str, Path],
                 overwrite: bool = True) -> Path:
        """Move file from source to destination"""
        import shutil
        
        src = Path(src)
        dst = Path(dst)
        
        if not src.exists():
            raise FileNotFoundError(f"Source file not found: {src}")
        
        dst.parent.mkdir(parents=True, exist_ok=True)
        
        if dst.exists() and not overwrite:
            raise FileExistsError(f"Destination file exists: {dst}")
        
        shutil.move(src, dst)
        return dst
    
    @staticmethod
    def delete_file(filepath: Union[str, Path]) -> bool:
        """Delete file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            return False
        
        filepath.unlink()
        return True
    
    @staticmethod
    def find_latest_file(directory: Union[str, Path], 
                        pattern: str = "*") -> Optional[Path]:
        """Find the latest modified file in directory"""
        directory = Path(directory)
        
        if not directory.exists():
            return None
        
        files = list(directory.glob(pattern))
        
        if not files:
            return None
        
        # Sort by modification time
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return files[0]
    
    @staticmethod
    def find_files_by_size(directory: Union[str, Path],
                          min_size_kb: float = 0,
                          max_size_kb: float = float('inf')) -> List[Dict]:
        """Find files by size range"""
        directory = Path(directory)
        
        if not directory.exists():
            return []
        
        files = []
        for filepath in directory.rglob("*"):
            if filepath.is_file():
                size_kb = filepath.stat().st_size / 1024
                
                if min_size_kb <= size_kb <= max_size_kb:
                    files.append({
                        'path': str(filepath),
                        'name': filepath.name,
                        'size_kb': size_kb
                    })
        
        return files
    
    @staticmethod
    def backup_file(filepath: Union[str, Path],
                   backup_suffix: str = ".backup") -> Optional[Path]:
        """Create backup of file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            return None
        
        backup_path = filepath.with_suffix(filepath.suffix + backup_suffix)
        
        # Add timestamp if backup already exists
        if backup_path.exists():
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = filepath.with_suffix(f"{filepath.suffix}.{timestamp}{backup_suffix}")
        
        return FileHandler.copy_file(filepath, backup_path)
    
    @staticmethod
    def merge_json_files(filepaths: List[Union[str, Path]], 
                        output_path: Union[str, Path]) -> Path:
        """Merge multiple JSON files"""
        merged_data = []
        
        for filepath in filepaths:
            filepath = Path(filepath)
            if filepath.exists():
                data = FileHandler.read_json(filepath)
                if isinstance(data, list):
                    merged_data.extend(data)
                else:
                    merged_data.append(data)
        
        return FileHandler.write_json(merged_data, output_path)
    
    @staticmethod
    def split_json_file(filepath: Union[str, Path],
                       chunk_size: int = 100,
                       output_dir: Union[str, Path] = None) -> List[Path]:
        """Split large JSON file into chunks"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        data = FileHandler.read_json(filepath)
        
        if not isinstance(data, list):
            raise ValueError("JSON data must be a list to split")
        
        if output_dir is None:
            output_dir = filepath.parent / f"{filepath.stem}_chunks"
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_files = []
        n_chunks = (len(data) + chunk_size - 1) // chunk_size
        
        for i in range(n_chunks):
            chunk_data = data[i*chunk_size:(i+1)*chunk_size]
            chunk_file = output_dir / f"{filepath.stem}_chunk_{i+1:03d}.json"
            
            FileHandler.write_json(chunk_data, chunk_file)
            output_files.append(chunk_file)
        
        return output_files
    
    @staticmethod
    def validate_json(filepath: Union[str, Path]) -> bool:
        """Validate JSON file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            return False
        
        try:
            with open(filepath, 'r') as f:
                json.load(f)
            return True
        except json.JSONDecodeError:
            return False
    
    @staticmethod
    def count_lines(filepath: Union[str, Path]) -> int:
        """Count lines in file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            return 0
        
        with open(filepath, 'r') as f:
            return sum(1 for _ in f)
    
    @staticmethod
    def get_file_hash(filepath: Union[str, Path], 
                     algorithm: str = "md5") -> str:
        """Get file hash"""
        import hashlib
        
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        hash_func = getattr(hashlib, algorithm)()
        
        with open(filepath, 'rb') as f:
            # Read file in chunks to handle large files
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        
        return hash_func.hexdigest()
    
    @staticmethod
    def compare_files(file1: Union[str, Path], 
                     file2: Union[str, Path]) -> Dict:
        """Compare two files"""
        file1 = Path(file1)
        file2 = Path(file2)
        
        if not file1.exists():
            raise FileNotFoundError(f"File not found: {file1}")
        if not file2.exists():
            raise FileNotFoundError(f"File not found: {file2}")
        
        info1 = FileHandler.get_file_info(file1)
        info2 = FileHandler.get_file_info(file2)
        
        hash1 = FileHandler.get_file_hash(file1)
        hash2 = FileHandler.get_file_hash(file2)
        
        return {
            'files': [info1, info2],
            'size_equal': info1['size_bytes'] == info2['size_bytes'],
            'hash_equal': hash1 == hash2,
            'same_content': hash1 == hash2,
            'size_difference': abs(info1['size_bytes'] - info2['size_bytes']),
            'hash1': hash1,
            'hash2': hash2
        }

# Convenience functions
def list_pdb_files(directory: Union[str, Path] = None) -> List[Path]:
    """List PDB files in directory"""
    if directory is None:
        directory = paths.DESIGNS_DIR
    
    return FileHandler.list_files(directory, "*.pdb")

def list_json_files(directory: Union[str, Path] = None) -> List[Path]:
    """List JSON files in directory"""
    if directory is None:
        directory = paths.RESULTS_DIR
    
    return FileHandler.list_files(directory, "*.json", recursive=True)

def list_csv_files(directory: Union[str, Path] = None) -> List[Path]:
    """List CSV files in directory"""
    if directory is None:
        directory = paths.RESULTS_DIR
    
    return FileHandler.list_files(directory, "*.csv", recursive=True)

def save_results(data: Any, filename: str, format: str = "json") -> Path:
    """Save results with automatic path handling"""
    if format == "json":
        filepath = paths.RESULTS_DIR / filename
        if not filename.endswith(".json"):
            filepath = filepath.with_suffix(".json")
        return FileHandler.write_json(data, filepath)
    
    elif format == "csv":
        import pandas as pd
        filepath = paths.RESULTS_DIR / filename
        if not filename.endswith(".csv"):
            filepath = filepath.with_suffix(".csv")
        
        if isinstance(data, pd.DataFrame):
            data.to_csv(filepath, index=False)
        else:
            pd.DataFrame(data).to_csv(filepath, index=False)
        
        return filepath
    
    else:
        raise ValueError(f"Unsupported format: {format}")

def load_results(filename: str, format: str = "json") -> Any:
    """Load results with automatic path handling"""
    if format == "json":
        filepath = paths.RESULTS_DIR / filename
        if not filename.endswith(".json"):
            filepath = filepath.with_suffix(".json")
        return FileHandler.read_json(filepath)
    
    elif format == "csv":
        import pandas as pd
        filepath = paths.RESULTS_DIR / filename
        if not filename.endswith(".csv"):
            filepath = filepath.with_suffix(".csv")
        return pd.read_csv(filepath)
    
    else:
        raise ValueError(f"Unsupported format: {format}")

def main():
    """Test file handling utilities"""
    print("Testing FileHandler utilities...")
    
    # Create test directory
    test_dir = paths.RESULTS_DIR / "test_file_handling"
    test_dir.mkdir(exist_ok=True)
    
    # Test JSON operations
    test_data = {"test": "data", "number": 42, "list": [1, 2, 3]}
    json_file = test_dir / "test.json"
    
    FileHandler.write_json(test_data, json_file)
    loaded_data = FileHandler.read_json(json_file)
    
    print(f"✓ JSON test: {test_data == loaded_data}")
    
    # Test file info
    info = FileHandler.get_file_info(json_file)
    print(f"✓ File info: {info['name']} ({info['size_bytes']} bytes)")
    
    # Test file listing
    files = FileHandler.list_files(test_dir, "*.json")
    print(f"✓ Found {len(files)} JSON files")
    
    # Clean up
    import shutil
    shutil.rmtree(test_dir)
    
    print("✅ All file handling tests passed!")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())