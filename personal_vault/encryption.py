"""macOS encrypted disk-image operations. No password is persisted here."""
import plistlib
import subprocess
from pathlib import Path

DEFAULT_IMAGE = Path.home() / 'PersonalVault.sparsebundle'
DEFAULT_MOUNT = Path('/Volumes/PersonalVault')

def encrypted(image):
    result = subprocess.run(['hdiutil', 'isencrypted', '-plist', str(image)], capture_output=True, check=True)
    info = plistlib.loads(result.stdout)
    return info.get('encrypted') is True

def mounted(image, mount):
    image, mount = Path(image).expanduser().resolve(), Path(mount).expanduser().resolve()
    if not image.exists():
        return False
    data = subprocess.run(['hdiutil', 'info', '-plist'], capture_output=True, check=True)
    for entry in plistlib.loads(data.stdout).get('images', []):
        if Path(entry.get('image-path', '/')).resolve() != image or entry.get('image-encrypted') is not True:
            continue
        for entity in entry.get('system-entities', []):
            if entity.get('mount-point') and Path(entity['mount-point']).resolve() == mount:
                return True
    return False

def require_open(image, mount):
    if not mounted(image, mount):
        raise ValueError('Vault is locked or its encrypted image is not mounted at %s. Open it using vault.py open.' % mount)
