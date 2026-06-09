import logging
import sys

import click

from agent.config import config


def _setup_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
        stream=sys.stderr,
    )


@click.command()
@click.option(
    "--log-level",
    default=None,
    help="Logging level (DEBUG, INFO, WARNING). Overrides AGENT_LOG_LEVEL env var.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Run agent but skip writing to Google Sheets.",
)
def main(log_level: str | None, dry_run: bool) -> None:
    """Run the bookstore scraper agent."""
    level = log_level or config.log_level
    _setup_logging(level)

    logger = logging.getLogger(__name__)
    logger.info("Starting bookstore scraper agent")
    logger.info("Regions: Georgia USA, Ottawa Canada")
    logger.info("Target: %d bookstores per region", config.min_bookstores_per_region)

    if dry_run:
        logger.warning("DRY RUN mode: Google Sheets writes are disabled")
        import unittest.mock
        import agent.tool_handlers.sheets as sheets_module
        sheets_module.write_to_sheet = unittest.mock.Mock(
            return_value={"status": "dry_run", "rows_written": 0}
        )

    from agent.agent_loop import run_agent
    result = run_agent()

    logger.info("Agent complete.")
    logger.info("Total bookstores stored: %d", result["total"])
    for region, data in result["by_region"].items():
        logger.info("  %s: %d bookstores", region, data["count"])

    click.echo(f"\nDone! Stored {result['total']} bookstores total.")
    for region, data in result["by_region"].items():
        click.echo(f"  {region}: {data['count']}")


if __name__ == "__main__":
    main()
