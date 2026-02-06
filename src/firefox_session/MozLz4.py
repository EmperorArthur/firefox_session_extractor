"""
Mozilla Lz4 compressed data handler.

Data is in the format MAGIC_START + uncompressed_size + compressed_data.
uncompressed_size is an `int_32`.
"""

from argparse import ArgumentParser
from logging import getLogger
from struct import error as struct_error

from lz4.block import compress as _lz4_compress, decompress as _lz4_decompress

from _cli_common import add_parser_arguments, read_input, write_output

_MAGIC_START = b"mozLz40\x00"
logger = getLogger(__name__)

def is_mozlz4(data: bytes) -> bool:
    """
    Quick check to see if data is Mozilla Lz4 compressed.
    """
    return len(data) > 12 and data[0:8] == _MAGIC_START

def decompress(data: bytes) -> bytes:
    """
    Decompress Mozilla Lz4 data.
    :param data: Mozilla Lz4 compressed data.
    :return: Uncompressed data.
    """
    if not is_mozlz4(data):
        raise struct_error("Data not in Mozilla Lz4 format.")
    return _lz4_decompress(data[8:])


def compress(data: bytes) -> bytes:
    """
    Compress Mozilla Lz4 data.
    :param data: Uncompressed data.
    :return:  Compressed data.
    """
    return _MAGIC_START + _lz4_compress(data)


def cli():
    """
    Simple argparse based CLI for data compression / decompression.
    """
    parser = ArgumentParser(
        description="Extract a Mozilla Lz4 compressed file.  Often 'jsonlz4'.",
        epilog="WARNING: This ignores file formats, and does not check before overwriting existing files.",
    )
    add_parser_arguments(parser)
    parser.add_argument("-c", "--compress", action="store_true", help="Compress a file as Mozilla Lz4.")
    args = parser.parse_args()

    input_data = read_input(args.input, logger)

    output_data = b''
    if args.compress:
        output_data = compress(input_data)
    else:
        output_data = decompress(input_data)

    write_output(args.output, output_data, logger)

if __name__ == "__main__":
    cli()
