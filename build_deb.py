"""Local binary build for Debian-family systems."""
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as work:
    stage = Path(work)/'package'
    control = stage/'DEBIAN/control'
    control.parent.mkdir(parents=True)
    control.write_text('''Package: clevergirl-osint
Version: 2.0.0-1
Architecture: all
Priority: optional
Section: utils
Maintainer: Local builder <local@example.invalid>
Conflicts: clevergirl
Depends: python3 (>= 3.11), python3-reportlab, ca-certificates
Description: Public records and local case reports in the terminal
''')
    lib = stage/'usr/share/clevergirl-osint/clevergirl'
    lib.mkdir(parents=True)
    for path in (root/'clevergirl').glob('*.py'):
        shutil.copy(path,lib)
    exe = stage/'usr/bin/clevergirl-osint'
    exe.parent.mkdir(parents=True)
    exe.write_text('#!/usr/bin/python3 -I\nimport sys\nsys.path.insert(0,"/usr/share/clevergirl-osint")\nfrom clevergirl.__main__ import main\nsys.exit(main())\n')
    exe.chmod(0o755)
    (exe.parent/'clevergirl').symlink_to(exe.name)
    docs = stage/'usr/share/doc/clevergirl-osint'
    docs.mkdir(parents=True)
    shutil.copy(root/'LICENSE', docs/'copyright')
    shutil.copy(root/'README.md', docs)
    subprocess.run(['dpkg-deb','--build','--root-owner-group',stage,root/'clevergirl-osint_2.0.0-1_all.deb'],check=True)
