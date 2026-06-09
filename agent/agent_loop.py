import json
import logging
from typing import Any

import anthropic

from agent.config import config
from agent.prompts import build_system_prompt
from agent.tools import TOOL_SCHEMAS, dispatch

logger = logging.getLogger(__name__)


def run_agent() -> dict[str, Any]:
    client = anthropic.Anthropic(api_key=config.anthropic_api_key)
    system_prompt = build_system_prompt(min_per_region=config.min_bookstores_per_region)

    messages: list[dict] = []
    messages.append({
        "role": "user",
        "content": (
            "Please find independent bookstores in Georgia, USA and Ottawa, Canada. "
            "Collect name, address, email, phone, website, Facebook, Instagram, and TikTok for each. "
            f"Aim for at least {config.min_bookstores_per_region} bookstores per region. "
            "When done, make sure to call write_to_sheet to save everything."
        ),
    })

    iteration = 0
    total_tool_calls = 0

    while iteration < config.max_iterations:
        iteration += 1
        logger.info("Agent iteration %d/%d", iteration, config.max_iterations)

        response = client.messages.create(
            model="claude-opus-4-8",
            max_tokens=16000,
            thinking={"type": "adaptive"},
            output_config={"effort": "high"},
            system=system_prompt,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )

        messages.append({"role": "assistant", "content": response.content})

        logger.debug(
            "stop_reason=%s, content_blocks=%d",
            response.stop_reason,
            len(response.content),
        )

        if response.stop_reason == "end_turn":
            logger.info("Agent finished after %d iterations, %d tool calls", iteration, total_tool_calls)
            break

        if response.stop_reason != "tool_use":
            logger.warning("Unexpected stop_reason: %s", response.stop_reason)
            break

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            total_tool_calls += 1
            logger.info("Tool call [%d]: %s", total_tool_calls, block.name)

            try:
                result = dispatch(block.name, block.input)
            except Exception as exc:
                logger.error("Tool %s raised: %s", block.name, exc)
                result = {"error": str(exc)}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result, default=str),
            })

        messages.append({"role": "user", "content": tool_results})
    else:
        logger.warning("Agent hit max iterations (%d)", config.max_iterations)

    from agent.tool_handlers.state import get_stored_bookstores
    return get_stored_bookstores()
