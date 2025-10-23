from setuptools import setup, find_packages

setup(
    name="arxiv-query-pipeline",
    version="0.1.0",
    packages=find_packages(exclude=["tests", "tests.*"]),
    python_requires=">=3.8",
)
