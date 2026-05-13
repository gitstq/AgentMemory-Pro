# -*- coding: utf-8 -*-
"""
AgentMemory-Pro 安装配置
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="agentmemory-pro",
    version="1.0.0",
    description="轻量级 AI Agent 跨会话持久化记忆引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="AgentMemory-Pro Team",
    license="MIT",
    python_requires=">=3.8",
    packages=find_packages(),
    package_dir={"agentmemory": "agentmemory"},
    entry_points={
        "console_scripts": [
            "agentmemory=agentmemory.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)
