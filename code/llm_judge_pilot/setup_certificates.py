#!/usr/bin/env python3
"""Create a project-local CA bundle from public macOS system roots (offline)."""
from pathlib import Path
import hashlib
import ssl
import subprocess
import sys


def main():
    if sys.platform != 'darwin':
        raise SystemExit('This helper is for macOS. Use your platform CA setup instead.')
    # Only public system roots. No private keys, login keychain, or API credentials.
    # The system PEM also works when keychain export is restricted by the host.
    system_pem=Path('/etc/ssl/cert.pem')
    if system_pem.is_file():
        pem=system_pem.read_bytes()
    else:
        result = subprocess.run([
            '/usr/bin/security', 'find-certificate', '-a', '-p',
            '/System/Library/Keychains/SystemRootCertificates.keychain'
        ], check=True, capture_output=True)
        pem = result.stdout
    if b'-----BEGIN CERTIFICATE-----' not in pem:
        raise SystemExit('No system roots were exported; no file written.')
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cadata=pem.decode('ascii'))
    if context.verify_mode != ssl.CERT_REQUIRED or not context.check_hostname:
        raise SystemExit('Certificate verification must remain enabled.')
    dest = Path(__file__).resolve().parent.parent / 'outputs/llm_judge_tls'
    dest.mkdir(exist_ok=True)
    path = dest / 'macos_system_roots.pem'
    path.write_bytes(pem)
    print('Created public system CA bundle:', path)
    print('Loaded CA certificates:', context.cert_store_stats()['x509_ca'])
    print('SHA256:', hashlib.sha256(pem).hexdigest())
    print('Run this in the SAME terminal as the judge command:')
    print('export SSL_CERT_FILE="' + str(path) + '"')


if __name__ == '__main__':
    main()
