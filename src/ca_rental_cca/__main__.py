"""Allow running as `python -m ca_rental_cca`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
