"""Command-line interface for ValidPyKit."""
import argparse
import json
import re
from pathlib import Path
from . import validate, __version__
from ._json import loads

NAMES = ('email', 'phone', 'url', 'password', 'ipv4', 'ipv6', 'integer', 'numeric', 'alphabetic', 'alphanumeric', 'empty', 'date', 'indian_phone', 'pin_code', 'username', 'required', 'uuid', 'hex_color', 'digits', 'lowercase', 'uppercase', 'ascii_text', 'slug', 'hexadecimal', 'binary', 'octal', 'time', 'iso_datetime', 'port', 'mac_address', 'domain', 'json_text', 'positive', 'negative')

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='validpykit', description='Validate values and JSON documents.')
    parser.add_argument('--version', action='version', version=__version__)
    sub = parser.add_subparsers(dest='command', required=True)
    for name in (*NAMES, 'ip', 'check', 'length', 'number_range', 'regex', 'file_extension'):
        p = sub.add_parser(name)
        p.add_argument('value', help='JSON file path' if name == 'check' else 'Value to validate')
        p.add_argument('--json', action='store_true', help='Output JSON')
        if name == 'length':
            p.add_argument('--minimum', type=int, default=0)
            p.add_argument('--maximum', type=int)
        elif name == 'number_range':
            p.add_argument('--minimum', type=float, required=True)
            p.add_argument('--maximum', type=float, required=True)
        elif name == 'regex':
            p.add_argument('--pattern', required=True)
        elif name == 'file_extension':
            p.add_argument('--allowed', nargs='+', required=True)
    args = parser.parse_args(argv)
    name, value = args.command, args.value
    try:
        if name == 'check':
            loads(Path(value).read_text(encoding='utf-8'))
            valid = True
        elif name == 'ip':
            valid = validate.ipv4(value) or validate.ipv6(value)
        elif name in ('length', 'number_range'):
            valid = getattr(validate, name)(value, args.minimum, args.maximum)
        elif name == 'regex':
            valid = validate.regex(value, args.pattern)
        elif name == 'file_extension':
            valid = validate.file_extension(value, args.allowed)
        else:
            valid = getattr(validate, name)(value)
    except (OSError, UnicodeError) as exc:
        parser.exit(2, f'validpykit: {exc}\n')
    except (ValueError, RecursionError):
        valid = False
    except re.error as exc:
        parser.exit(2, f'validpykit: invalid regex: {exc}\n')
    print(json.dumps({'validator': name, 'valid': valid}) if args.json else ('Valid' if valid else 'Invalid'))
    return 0 if valid else 1

