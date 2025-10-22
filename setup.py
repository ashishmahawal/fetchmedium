from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="fetchmedium",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A CLI tool to fetch, save, and summarize Medium articles",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/fetchmedium",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Build Tools",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "click>=8.1.7",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.3",
        "weasyprint>=60.0",
        "anthropic>=0.25.0",
        "rich>=13.7.0",
        "python-dotenv>=1.0.0",
        "lxml>=5.0.0",
        "Pillow>=10.2.0",
        "selenium>=4.15.0",
        "webdriver-manager>=4.0.0",
    ],
    entry_points={
        "console_scripts": [
            "fetchmedium=fetchmedium.cli:main",
        ],
    },
)
