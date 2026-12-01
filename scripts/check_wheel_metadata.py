"""Check the wheel dependency rule enforced by the public package index."""

import sys
from email import policy
from email.parser import BytesParser
from zipfile import ZipFile

from packaging.requirements import Requirement


def main():
    wheel = sys.argv[1]
    with ZipFile(wheel) as archive:
        (metadata_path,) = [
            name for name in archive.namelist() if name.endswith(".dist-info/METADATA")
        ]
        metadata = BytesParser(policy=policy.default).parsebytes(archive.read(metadata_path))

    requirements = [Requirement(value) for value in metadata.get_all("Requires-Dist", [])]
    direct = [requirement.name for requirement in requirements if requirement.url]
    if direct:
        raise SystemExit(
            f"{wheel}: direct URL dependencies are rejected by PyPI: {', '.join(direct)}"
        )


if __name__ == "__main__":
    main()
