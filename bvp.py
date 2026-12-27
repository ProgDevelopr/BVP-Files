"""Bracket value pairs (BVP) file extension implementation."""

from os.path import isfile
from sys import exit as e
from sys import stderr
from typing import Iterator, NoReturn

RED = "\x1b[38;2;255;0;20m"
GREEN = "\x1b[38;2;0;200;0m"
YELLOW = "\x1b[38;2;250;200;0m"
BLUE = "\x1b[38;2;50;170;230m"
RESET = "\x1b[0m"


def error(msg: str) -> NoReturn:
    """
    Prints the error messages.

    Args:
        msg: The error message.
    """
    print(f"[{RED}-{RESET}] {msg}", file=stderr)
    e(1)


def success(msg: str) -> None:
    """
    Prints the success messages.

    Args:
        msg: The success message.
    """
    print(f"[{GREEN}+{RESET}] {msg}")


def warning(msg: str) -> None:
    """
    Prints the warning messages.

    Args:
        msg: The warning message.
    """
    print(f"[{YELLOW}~{RESET}] {msg}")


def info(msg: str) -> None:
    """
    Prints the info messages.

    Args:
        msg: The info message.
    """
    print(f"[{BLUE}i{RESET}] {msg}")


def format_key(string: str) -> str:
    """
    Formats the given string to be a .bvp key.

    Args:
        string: The string to format.
    """
    return string.split("]", maxsplit=1)[0].removeprefix("[").strip()


def format_value(string: str) -> str:
    """
    Formats the given string to be a .bvp value.

    Args:
        string: The string to format.
    """
    return string.split("]", maxsplit=1)[1].strip()


class BVPFile:
    """A class to deal with .bvp files."""

    @staticmethod
    def _load_bvp(filenm) -> dict[str, str]:
        """
        Returns the contents of a .bvp file using a python dictionary.

        Args:
            filenm: The .bvp file.
        """
        try:
            with open(file=filenm, mode="r", encoding="utf-8") as f:
                valid_lines = [
                    x.split(sep="#")[0].strip()
                    for x in f.readlines()
                    if not x.startswith("#") and x.strip()
                ]
            formatted_lines = {format_key(x): format_value(x) for x in valid_lines}
            open_bracket_symbol = "\x00OPEN\x00"
            close_bracket_symbol = "\x00CLOSE\x00"
            unpacked = {}
            for k, v in formatted_lines.items():
                v = v.replace("[[", open_bracket_symbol).replace(
                    "]]", close_bracket_symbol
                )
                if v.count("[") != v.count("]"):
                    error("Bracket(s) are not closed properly.")
                start = 0
                while True:
                    start = v.find("[", start)
                    if start == -1:
                        break
                    end = v.find("]", start)
                    if end == -1:
                        error('Missing "]".')
                    reference = v[start + 1 : end]
                    replacement = unpacked.get(format_key(reference), reference)
                    v = v[:start] + replacement + v[end + 1 :]
                    start += len(replacement)
                v = v.replace(open_bracket_symbol, "[").replace(
                    close_bracket_symbol, "]"
                )
                unpacked[k] = v
            return unpacked
        except IndexError:
            error("A line was found to be not correctly formatted.")

    def __init__(self, filenm) -> None:
        self.filenm = filenm
        if not isfile(filenm):
            error(f'Couldn\'t read "{filenm}."')
        self.content = self._load_bvp(self.filenm)

    def add_kwargs(self, append: bool = False, **kwargs) -> None:
        """
        Adds key-value pairs using keyword arguments.

        Args:
            append: Will append the file if set to True, will write if not.
            **kwargs: the key=value pairs.
        """
        if not kwargs:
            info("No inputs were given.")
        else:
            mode = "a" if append else "w"
            with open(file=self.filenm, mode=mode, encoding="utf-8") as f:
                for k, v in kwargs.items():
                    k_stripped = k.strip()
                    v_stripped = v.strip()
                    f.writelines((f"[{k_stripped}] {v_stripped}\n"))
            self.content = self._load_bvp(self.filenm)
            success(
                f'{"Appended" if append else "Wrote"} keyword arguments to "{self.filenm}"'
            )

    def add_dict(self, d: dict, append: bool = False) -> None:
        """
        Adds key-value pairs using a dictionary.

        Args:
            d: the dictionary.
            append: Will append the file if set to True, will write if not.
        """
        if not d:
            info("No inputs were given.")
        else:
            mode = "a" if append else "w"
            with open(file=self.filenm, mode=mode, encoding="utf-8") as f:
                for k, v in d.items():
                    k_stripped = k.strip()
                    v_stripped = v.strip()
                    f.writelines((f"[{k_stripped}] {v_stripped}\n"))
            self.content = self._load_bvp(self.filenm)
            success(
                f'{"Appended" if append else "Wrote"} dictionary to "{self.filenm}"'
            )

    def get(self, key, warn=True) -> str | None:
        """
        Returns the value of a given key, returns None if the key doesn't exist.

        Args:
            key: The key to look for.
            warn: Enables warnings if it is set to True.
        """
        value = self.content.get(str(key))
        if value is None and warn:
            warning(f'Key "{key}" not found.')
        return value

    def pprint(self, end="\n", sep=":", inform_if_empty=False) -> None:
        """
        Pretty prints the file.

        Args:
            end: The ending of each line.
            sep: The thing that seperates the keys and values.
            inform_if_empty: If True, print a message when the file has no keys.
        """
        if not inform_if_empty and self.content:
            info(f'File "{self.filenm}" might be empty.')
        else:
            longest_key = max(len(k) for k in self.content) + len(sep) + 1
            for k, v in self.content.items():
                print(f"{f'{k}{sep}':<{longest_key}}{v}", end=end)

    def __getitem__(self, key) -> str | None:
        return self.content.get(str(key))

    def __iter__(self) -> Iterator[tuple[str, str]]:
        return iter(self.content.items())

    def __eq__(self, value: object) -> bool:
        if isinstance(value, BVPFile):
            return value.content == self.content
        if isinstance(value, dict):
            return value == self.content
        return NotImplemented

    def __bool__(self) -> bool:
        return bool(self.content)

    def __len__(self) -> int:
        return len(self.content)
