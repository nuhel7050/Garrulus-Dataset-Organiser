"""
Setup script for Garrulus Dataset Organiser library.
"""

from setuptools import setup, find_packages
import os

# Read the README file for long description
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "A comprehensive library for managing drone imagery and ROS bag data"

setup(
    name="garrulus-dataset-organiser",
    version="1.0.0",
    description="A comprehensive library for managing drone imagery and ROS bag data",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="Garrulus Dataset Organiser Team",
    author_email="contact@garrulus-dataset-organiser.com",
    url="https://github.com/yourusername/garrulus-dataset-organiser",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Multimedia :: Graphics :: Graphics Conversion",
        "Topic :: Database",
    ],
    python_requires=">=3.8",
    install_requires=[
        "Pillow>=8.0.0",
        "tifffile>=2021.1.14",
        "PyYAML>=5.4.0",
        "pandas>=1.3.0",
        "openpyxl>=3.0.0",
        "exifread>=2.3.0",
    ],
    extras_require={
        "ros": ["rosbag"],
        "dev": [
            "pytest>=6.0",
            "pytest-cov",
            "black",
            "flake8",
            "mypy"
        ],
        "docs": [
            "sphinx",
            "sphinx-rtd-theme",
            "sphinx-autodoc-typehints"
        ],
    },
    entry_points={
        "console_scripts": [
            "garrulus-cli=cli.main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "cli": [
            "config/*.yaml",
            "schemas/*.json",
        ],
    },
    keywords=[
        "drone", "imagery", "ros", "bag", "metadata", "database", 
        "campaign", "flight", "parsing", "exif", "tiff"
    ],
    project_urls={
        "Bug Reports": "https://github.com/yourusername/garrulus-dataset-organiser/issues",
        "Source": "https://github.com/yourusername/garrulus-dataset-organiser",
        "Documentation": "https://garrulus-dataset-organiser.readthedocs.io/",
    },
)
