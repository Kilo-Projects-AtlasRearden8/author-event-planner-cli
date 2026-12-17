"""Allow ``python -m booklaunch`` to run the CLI."""

from .cli import main

raise SystemExit(main())
