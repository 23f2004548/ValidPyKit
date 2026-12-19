"""ValidPyKit: simple Python data validation."""
from . import validate
from .schema import Rule, Result, Schema, ValidationError
from .chain import Validator
from .decorators import validate_argument

__version__ = "1.0.0rc1"
__all__ = ["validate", "Rule", "Result", "Schema", "ValidationError", "Validator", "validate_argument"]
from .schema import Field, CrossRule, ListSchema
__all__ += ["Field", "CrossRule", "ListSchema"]
from .files import validate_json_file, validate_csv_file
__all__ += ["validate_json_file", "validate_csv_file"]
