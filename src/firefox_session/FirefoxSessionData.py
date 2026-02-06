import datetime
import json
import logging
from argparse import ArgumentParser
from typing import Generator, Optional

from MozLz4 import is_mozlz4, decompress as mozlz4_decompress
from _cli_common import add_parser_arguments, read_input, write_output

logger = logging.getLogger(__name__)

class FirefoxSessionData:

    def __init__(self, parsed: dict):
        self.data: dict = parsed
        if self.data.get("version") != ["sessionrestore", 1]:
            raise TypeError("Not Firefox Session Restore Data (v1).")
        # @todo: Add json schema validation

    def __repr__(self):
        return f"<FirefoxSessionData: {id(self)}>"

    @classmethod
    def from_json(cls, raw_json: bytes) -> "FirefoxSessionData":
        return cls(json.loads(raw_json))

    def get_stats(self):
        session = self.data["session"]
        windows = self.data["windows"]
        saved_groups = self.data["savedGroups"]
        start_time = datetime.datetime.fromtimestamp(session["startTime"] / 1000)
        end_time = datetime.datetime.fromtimestamp(session["lastUpdate"] / 1000)
        open_tabs = [len(window["tabs"]) for window in windows]
        return {
            "start_time": start_time,
            "end_time": end_time,
            "length": start_time - end_time,
            "windows": {
                "count": len(windows),
                "total_tabs": sum(open_tabs),
                "open_tabs": open_tabs,
            },
            "savedGroups": {"count": len(saved_groups)},
        }

    @staticmethod
    def _get_tab_url(tab: dict) -> Optional[str]:
        """
        Obtain the uri for the current tab (if it has one).

        Also excludes "about:newtab"

        Details:
        * A tab may have no entries.
        * A tab may have multiple entries, but only one is actually the page the user is on.
          * Entries seem to be based on back/forward button (or similar).
        :param tab:
        :return:
        """
        entries: list[dict] = tab["entries"]
        i = tab["index"] - 1
        if not len(entries):
            return None
        uri = entries[i]["url"]
        if uri == "about:newtab":
            return None
        return uri

    def get_tabs_per_window(self) -> Generator[list[str]]:
        windows = self.data["windows"]
        for window in windows:
            yield [self._get_tab_url(tab) for tab in window["tabs"]]

    def simple_tab_output(self) -> str:
        out_buffer = ""
        windows = self.get_tabs_per_window()
        for window in windows:
            out_buffer += "==================================================================\n"
            for tab in window:
                out_buffer += tab + "\n" if tab else ""
        return out_buffer


def cli():
    """
    Simple argparse based CLI for data extraction.
    """
    parser = ArgumentParser(
        description="Extract data from a Firefox 'sessionstore-backups' file."
    )
    add_parser_arguments(parser)
    args = parser.parse_args()

    input_data = read_input(args.input, logger)
    if is_mozlz4(input_data):
        input_data = mozlz4_decompress(input_data)
    parsed = FirefoxSessionData.from_json(input_data)
    output_data = parsed.simple_tab_output().encode("utf-8")
    write_output(args.output, output_data, logger)

if __name__ == "__main__":
    cli()
