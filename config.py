"""LLM configuration."""

import os

# 二选一：openai（ChatOpenAI 兼容）或 anthropic（Claude，如智谱 bigmodel）
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic").lower()  # "openai" | "anthropic"

# OpenAI 兼容接口（当 LLM_PROVIDER=openai 时使用）
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "30"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2000"))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

# Anthropic/Claude（当 LLM_PROVIDER=anthropic 时使用，如智谱 https://open.bigmodel.cn/api/anthropic）
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "https://open.bigmodel.cn/api/anthropic")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", os.getenv("LLM_API_KEY", ""))
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022")
ANTHROPIC_TIMEOUT = int(os.getenv("ANTHROPIC_TIMEOUT", os.getenv("LLM_TIMEOUT", "30")))
ANTHROPIC_MAX_TOKENS = int(os.getenv("ANTHROPIC_MAX_TOKENS", os.getenv("LLM_MAX_TOKENS", "2000")))
ANTHROPIC_TEMPERATURE = float(os.getenv("ANTHROPIC_TEMPERATURE", os.getenv("LLM_TEMPERATURE", "0.7")))
