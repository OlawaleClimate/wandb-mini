from setuptools import setup, find_packages

setup(
    name="wandb-mini",
    version="0.1.0",
    description="A minimal local experiment tracker inspired by wandb",
    author="OlawaleClimate",
    packages=find_packages(),
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "wandb-mini=wandb_mini.server:run_server",
        ],
    },
)\n