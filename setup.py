from setuptools import setup, find_packages
from pathlib import Path

# Read the README.md for long description
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="nxCheat_Splitter",
    version="1.1.0",  # updated version
    author="Ninjistix",
    description="A cross-platform tool to split Nintendo Switch cheat files into per-build-ID folders.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Ninjistix/nxCheat_Splitter",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=[],
    extras_require={
        "dnd": ["tkinterdnd2"],
    },
    entry_points={
        "console_scripts": [
            "nxcheat=nxCheat_Splitter:main"
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: MacOS",
        "Operating System :: POSIX :: Linux",
        "License :: OSI Approved :: MIT License",
        "Topic :: Utilities",
    ],
    python_requires=">=3.10",
)
