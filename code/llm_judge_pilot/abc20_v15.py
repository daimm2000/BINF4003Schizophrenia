"""Run the revised ABC20 evaluation in its own directory."""
import sys
import abc20
from prepare_abc20 import build, revised_out

if __name__ == '__main__':
    if sys.argv[1:] == ['prepare']:
        build(revised_out)
    else:
        abc20.out = revised_out
        abc20.main()
