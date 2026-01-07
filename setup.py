from setuptools import setup, find_packages

setup(
    name="phishing-detector",
    version="1.0.0",
    description="ML-based Phishing Website Detection System",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "scikit-learn>=1.3.0",
        "fastapi>=0.104.0",
        "uvicorn>=0.24.0",
        "pandas>=2.1.0",
        "numpy>=1.24.0",
        "joblib>=1.3.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
        "tldextract>=5.0.0",
        "python-multipart>=0.0.6",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "httpx>=0.25.0",
        ]
    },
)
