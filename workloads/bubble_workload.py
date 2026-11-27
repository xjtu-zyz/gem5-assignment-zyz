import pathlib

from gem5.resources.resource import BinaryResource

THIS_DIR = pathlib.Path(__file__).parent.absolute()

def BubbleWorkload():
    return BinaryResource(local_path=str(THIS_DIR / "bubble" / "bubble"))
