#!/usr/bin/env python3
"""Create, open, check or close your encrypted Personal Vault on macOS."""
import argparse
import getpass
import os
from pathlib import Path
import subprocess
import sys
from personal_vault.encryption import DEFAULT_IMAGE, DEFAULT_MOUNT, encrypted, mounted


def password():
    if not sys.stdin.isatty():
        raise ValueError('Run this command yourself in the macOS Terminal, not in an AI chat or non-interactive session.')
    return getpass.getpass('Vault password (never type this in AI chat): ')

def run_with_password(args, secret):
    subprocess.run(args, input=(secret + '\n').encode(), check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['create', 'open', 'close', 'status'])
    parser.add_argument('--image', type=Path, default=DEFAULT_IMAGE)
    parser.add_argument('--mount', type=Path, default=DEFAULT_MOUNT)
    parser.add_argument('--keychain', action='store_true', help='Open using macOS Finder so you can choose Keychain if offered')
    options = parser.parse_args()
    image = options.image.expanduser().absolute()
    mount = options.mount.expanduser().absolute()
    try:
        if options.action == 'create':
            if image.exists() or mount.exists():
                raise ValueError('Image or mount location already exists; no data was changed.')
            if any((p / '.git').exists() for p in (image.parent, *image.parents)):
                raise ValueError('Choose an image location outside Git repositories.')
            print('Create a password you can recover. It cannot be reset if lost. Run this command directly in Terminal.')
            first = password()
            second = getpass.getpass('Confirm vault password: ')
            if not first or first != second:
                raise ValueError('Passwords did not match or were empty; no image was created.')
            image.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            run_with_password(['hdiutil', 'create', '-size', '2g', '-fs', 'APFS', '-volname', 'PersonalVault', '-type', 'SPARSEBUNDLE', '-encryption', 'AES-256', '-stdinpass', str(image)], first)
            if not encrypted(image):
                raise ValueError('Could not verify image encryption; do not store notes in it.')
            print('Encrypted image created. Next run: python3 vault.py open')
        elif options.action == 'open':
            if mounted(image, mount):
                print('Vault is already open at', mount)
            else:
                if mount.exists():
                    raise ValueError('Mount location already exists. Refusing to open over it.')
                if not image.exists() or not encrypted(image):
                    raise ValueError('The expected encrypted image is missing or not encrypted.')
                if options.keychain:
                    if mount != DEFAULT_MOUNT:
                        raise ValueError('Keychain/Finder opening supports the default mount point only.')
                    subprocess.run(['open', str(image)], check=True)
                    print('Complete the macOS unlock dialog. If offered, choose to remember the password in Keychain. Then run python3 vault.py status.')
                else:
                    secret = password()
                    run_with_password(['hdiutil', 'attach', '-mountpoint', str(mount), '-nobrowse', '-stdinpass', str(image)], secret)
                    if not mounted(image, mount):
                        raise ValueError('Could not verify mounted encrypted image.')
                    print('Vault open at', mount)
        elif options.action == 'close':
            if not mounted(image, mount):
                raise ValueError('The expected encrypted image is not open at this mount point.')
            subprocess.run(['hdiutil', 'detach', str(mount)], check=True)
            print('Vault closed.')
        else:
            print('Vault is open.' if mounted(image, mount) else 'Vault is locked or unavailable.')
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print('Vault:', error, file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
