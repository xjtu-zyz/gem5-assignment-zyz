import pathlib

from gem5.resources.resource import BinaryResource

this_dir = pathlib.Path(__file__).parent.absolute()

def DAXPYWorkload():
    binary = BinaryResource(local_path=str(this_dir / "daxpy/daxpy-gem5"))
    return binary
