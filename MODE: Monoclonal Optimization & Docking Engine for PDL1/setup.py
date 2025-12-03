from setuptools import setup, find_packages
import pathlib

here = pathlib.Path(__file__).parent.resolve()
long_description = (here / "README.md").read_text(encoding="utf-8")

setup(
    name="mode-pdl1",
    version="1.0.0",
    description="Monoclonal Optimization & Docking Engine for PD-L1",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/MODE-PDL1",
    author="Your Name",
    author_email="your.email@example.com",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Bio-Informatics",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
    keywords="antibody, design, docking, pd-l1, bioinformatics",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.8, <4",
    install_requires=[
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "scikit-learn>=1.0.0",
        "matplotlib>=3.5.0",
        "seaborn>=0.11.0",
        "biopython>=1.79.0",
        "scipy>=1.7.0",
        "tqdm>=4.62.0",
        "pyyaml>=6.0",
        "requests>=2.26.0",
        "loguru>=0.6.0",
    ],
    extras_require={
        "docking": [
            "mdtraj>=1.9.7",
            "prody>=2.1.0",
            "nglview>=3.0.0",
        ],
        "ml": [
            "torch>=1.12.0",
            "transformers>=4.21.0",
        ],
        "dev": [
            "black>=22.3.0",
            "flake8>=4.0.0",
            "pytest>=7.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "mode-design=scripts.run_pipeline:main",
            "mode-validate=scripts.validate_antibody:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/yourusername/MODE-PDL1/issues",
        "Source": "https://github.com/yourusername/MODE-PDL1",
    },
)
