"""
Setup script for OpenSearch Export Tool
"""

from setuptools import setup, find_packages
import os

# Read README file
def read_readme():
    readme_path = os.path.join(os.path.dirname(__file__), 'README.md')
    if os.path.exists(readme_path):
        with open(readme_path, 'r', encoding='utf-8') as f:
            return f.read()
    return "OpenSearch Export Tool - A comprehensive tool for exporting data from OpenSearch"

# Read requirements
def read_requirements():
    req_path = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if os.path.exists(req_path):
        with open(req_path, 'r', encoding='utf-8') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    return []

setup(
    name="opensearch-export-tool",
    version="1.0.0",
    author="OpenSearch Tool Developer",
    author_email="developer@example.com",
    description="A comprehensive tool for exporting data from OpenSearch with GUI interface",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/example/opensearch-export-tool",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Database",
        "Topic :: System :: Archiving :: Backup",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "opensearch-export=opensearch_tool.main:main",
        ],
    },
    include_package_data=True,
    package_data={
        "opensearch_tool": ["*.yaml", "*.json"],
    },
    zip_safe=False,
    keywords="opensearch elasticsearch export backup data migration",
    project_urls={
        "Bug Reports": "https://github.com/example/opensearch-export-tool/issues",
        "Source": "https://github.com/example/opensearch-export-tool",
        "Documentation": "https://github.com/example/opensearch-export-tool/wiki",
    },
)