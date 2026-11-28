"""支持 ``python -m quicktodo`` 直接运行。"""

import sys

from quicktodo.cli import main

if __name__ == "__main__":
    sys.exit(main())
