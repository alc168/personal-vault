#!/usr/bin/env python3
"""Check for or explicitly apply a reviewed Personal Vault update."""
import argparse
import subprocess
import sys
from personal_vault import updates

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['check', 'apply', 'enable', 'disable'])
    parser.add_argument('--background', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--expected', help='Exact 40-character commit reviewed by the owner')
    args = parser.parse_args()
    try:
        if args.action == 'check':
            result = updates.check(force=not args.background)
            if args.background:
                updates.notify_if_new()
            else:
                print(updates.description(result))
        elif args.action == 'apply':
            if not args.expected:
                raise updates.UpdateError('Review the update and supply --expected with the exact commit ID.')
            print(updates.apply(args.expected))
        elif args.action == 'enable':
            success, message = updates.install_schedule()
            print(message)
            return 0 if success else 1
        else:
            print(updates.remove_schedule())
    except (updates.UpdateError, OSError, subprocess.SubprocessError) as error:
        print('Update:', error, file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
