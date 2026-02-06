"""
Internal use only.  This interface is NOT stable.
"""
import logging
import sys
from argparse import Action, ArgumentParser
from pathlib import Path


class LogLevelSetter(Action):
    def __call__(self, parser, namespace, values, option_string=None):
        logging.basicConfig(level=values)

def add_parser_arguments(parser: ArgumentParser) -> None:
    parser.add_argument(
        "-l",
        "--loglevel",
        help="Log level.",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        action=LogLevelSetter,
    )
    parser.add_argument("input", type=Path, help="Input file. Use '-' for STDIN.")
    parser.add_argument(
        "output", type=Path, help="Output file path.  Use '-' for STDOUT."
    )

def read_input(input_path: Path, logger: logging.Logger) -> bytes:
    """
    Read input from file or STDIN.
    """
    input_data = b""
    if not input_path or input_path == Path("-"):
        logger.debug("Reading from STDIN")
        input_data = sys.stdin.buffer.read()
    else:
        logger.debug("Reading from '%s'", input_path)
        input_data = input_path.read_bytes()
    logger.debug(f"Read {len(input_data)} bytes.")
    return input_data

def write_output(output_path: Path, output_data: bytes, logger: logging.Logger) -> None:
    """
    Write output to file or STDOUT.
    """
    if output_path == Path("-"):
        logger.debug(f"Writing %i bytes to STDOUT.", len(output_data))
        sys.stdout.buffer.write(output_data)
        logger.debug("Done writing to STDOUT.")
        return
    logger.debug(f"Writing %i bytes to '%s'.", len(output_data), output_path)
    output_path.write_bytes(output_data)
    logger.debug("Done writing to '%s'", output_path)
