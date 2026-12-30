"""Keep a local link to shared settings through an edit."""

from inspect import signature
from pathlib import Path
from tempfile import TemporaryDirectory
from dotenv import set_key

with TemporaryDirectory() as folder:
    source = Path(folder) / "shared"
    source.write_text("COLOR=red\n")
    link = Path(folder) / "local"
    link.symlink_to(source)
    kwargs = (
        {"follow_symlinks": True}
        if "follow_symlinks" in signature(set_key).parameters
        else {}
    )
    set_key(str(link), "COLOR", "blue", **kwargs)
    print(
        "link retained",
        link.is_symlink(),
        "shared updated",
        "blue" in source.read_text(),
    )
