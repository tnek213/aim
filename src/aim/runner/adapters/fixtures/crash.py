"""The happy run, cut off after the first tool result: no exit line, a message on stderr and
exit code 1."""

import sys

from aim.runner.adapters.fixtures._observed import write_hello


def main() -> None:
    write_hello()
    _ = sys.stderr.write("Error: the connection to the provider was lost\n")
    sys.exit(1)


if __name__ == "__main__":
    main()
