"""Entry point for `python -m navdeck`: starts NavDeck by calling main()."""

import sys

from navdeck.app import main

# Hand main()'s exit code to the system (0 = everything went fine).
sys.exit(main())
