#!/usr/bin/env python3
"""Run every PRD as Code validation rule (VAL-001 … VAL-012).

    python validators/validate.py examples/            # every product under examples/
    python validators/validate.py path/to/product --format json --strict
"""

import validate_references
import validate_schema
import validate_traceability
from cli import main

CHECKS = [validate_schema.check, validate_references.check, validate_traceability.check]

if __name__ == "__main__":
    main(CHECKS, "Validate PRD as Code specifications.")
