"""Setup for neo-cost — NEO AI Cost Optimizer CLI."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="neo-cost",
    version="1.0.0",
    description="NEO AI Cost Optimizer CLI — Real-time AI cost tracking, token attribution, "
                "GPU utilization monitoring, and intelligent model routing recommendations",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="NEO Engineering",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "click>=8.1.0",
        "rich>=13.0.0",
        "nvidia-ml-py>=12.535.0",
        "dpkt>=1.9.8",
        "tabulate>=0.9.0",
        "PyYAML>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "neo-cost=neo_cost.cli:cli",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
        "Topic :: Utilities",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
)