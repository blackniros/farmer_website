import os
import sys

# Configure UTF-8 for console output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from app import app, init_db, seed_db

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print("=" * 60)
    print(f"[+] KISAN CONNECT FARMER PORTAL RUNNING AT:")
    app.run(host='0.0.0.0', port=port, debug=False)
