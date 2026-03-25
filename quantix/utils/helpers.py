"""
Quantix — Shared Utilities (v2)
"""
from __future__ import annotations
import functools
import json
import logging
import time
from datetime import datetime
from typing import Any

from config.settings import LOG_LEVEL


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(f"quantix.{name}")
    if not logger.handlers:
        handler = logging.StreamHandler()
        fmt = "%(asctime)s [%(name)s] %(levelname)s — %(message)s"
        handler.setFormatter(logging.Formatter(fmt))
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))
    return logger


def score_to_risk_level(score: float) -> str:
    if score < 0.25:
        return "LOW"
    elif score < 0.50:
        return "MEDIUM"
    elif score < 0.75:
        return "HIGH"
    return "CRITICAL"


def timed(agent_name: str):
    def decorator(fn):
        @functools.wraps(fn)
        async def wrapper(*args, **kwargs):
            logger = get_logger(agent_name)
            t0 = time.time()
            result = await fn(*args, **kwargs)
            elapsed = round((time.time() - t0) * 1000, 1)
            logger.info(f"[{agent_name}] Completed in {elapsed}ms")
            return result
        return wrapper
    return decorator


def log_agent_output(agent_name: str, output: Any):
    logger = get_logger(agent_name)
    try:
        summary = output.model_dump() if hasattr(output, "model_dump") else str(output)
        logger.info(f"[{agent_name}] Output: {json.dumps(summary, default=str)[:500]}")
    except Exception:
        logger.info(f"[{agent_name}] Output logged (serialization skipped)")


def create_log_entry(agent_name: str, status: str, data: Any) -> dict:
    return {
        "agent": agent_name,
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "summary": data if isinstance(data, dict) else str(data)[:200],
    }
