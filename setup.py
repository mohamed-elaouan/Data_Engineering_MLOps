from setuptools import setup,find_packages

with open("dependencies.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="MLOPS",
    version="0.1",
    author="Mohamed elaouan",
    packages=find_packages(),
    install_requires = requirements,
)