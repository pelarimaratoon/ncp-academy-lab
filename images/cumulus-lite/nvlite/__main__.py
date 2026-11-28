import os
import sys

from .cli import nv_main, nvl_main

if __name__ == "__main__":
    prog = os.path.basename(os.environ.get("NVLITE_PROG", sys.argv[0]))
    sys.exit(nvl_main() if prog.startswith("nvl") else nv_main())
