# setup.py
from setuptools import setup, find_packages

setup(
    name='arsenal_ia',
    version='0.1.0',
    packages=find_packages(),
    install_requires=[
        'llama-cpp-python',
        'chromadb',
        'sentence-transformers',
        'rich',
        'python-dotenv',
        'psutil',
    ],
)