from setuptools import setup, find_packages

setup(
    name="wifi_channel_analyzer",
    version="1.0.0",
    author="ogetalha",
    description="A Wi-Fi channel occupancy and signal analyzer with live GUI visualization",
    packages=find_packages(),
    install_requires=[
        "pywifi",
        "matplotlib",
        "numpy",
        "comtypes"

    ],
    entry_points={
        "console_scripts": [
            "wifi-analyzer=wifi_channel_analyzer.main:main"
        ]
    },
)