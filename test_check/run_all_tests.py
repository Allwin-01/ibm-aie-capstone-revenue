import pytest
import sys

if __name__ == "__main__":
    # The '-v' flag gives verbose output
    exit_code = pytest.main(["-v"])
    sys.exit(exit_code)