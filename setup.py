"""
Setup configuration for SQLBridge.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Ler README
this_directory = Path(__file__).parent
long_description = (this_directory / "sqlbridge" / "README.md").read_text(encoding='utf-8')

setup(
    name="sqlbridge",
    version="1.0.0",
    author="SQLBridge Team",
    author_email="contact@sqlbridge.dev",
    description="A biblioteca Python mais simples para abstração SQL multi-banco de dados",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/thespamer/sqlbridge",
    packages=find_packages(exclude=["tests", "examples"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Database",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.7",
    install_requires=[
        # Sem dependências externas! Apenas Python padrão
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=0.990",
        ],
        "mysql": [
            "mysql-connector-python>=8.0.0",
            # ou "PyMySQL>=1.0.0",
        ],
        "postgresql": [
            "psycopg2-binary>=2.9.0",
            # ou "psycopg>=3.0.0",
        ],
        "oracle": [
            "oracledb>=1.0.0",
            # ou "cx_Oracle>=8.0.0",
        ],
        "sqlserver": [
            "pyodbc>=4.0.0",
            # ou "pymssql>=2.2.0",
        ],
        "db2": [
            "ibm_db>=3.0.0",
        ],
        "informix": [
            "IfxPy>=3.0.0",
        ],
        "all": [
            "mysql-connector-python>=8.0.0",
            "psycopg2-binary>=2.9.0",
            "oracledb>=1.0.0",
            "pyodbc>=4.0.0",
            "ibm_db>=3.0.0",
        ],
    },
    keywords="sql database mysql postgresql oracle sqlserver db2 informix sqlite abstraction translation",
    entry_points={
        'console_scripts': [
            'sqlbridge=sqlbridge.cli:main',
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/thespamer/sqlbridge/issues",
        "Source": "https://github.com/thespamer/sqlbridge",
        "Documentation": "https://sqlbridge.readthedocs.io",
    },
)
