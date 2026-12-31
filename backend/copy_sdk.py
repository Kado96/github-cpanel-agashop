import shutil
import os

source = r'E:\Application\jarvis-starter-kit\deliverables\application\jarvis-storage-sdk\jarvis_storage'
dest = r'E:\Application\jarvis-starter-kit\deliverables\application\github-cpanel-agashop\backend\jarvis_storage'

if not os.path.exists(dest):
    shutil.copytree(source, dest)
    print(f"Copied {source} to {dest}")
else:
    print(f"{dest} already exists")
