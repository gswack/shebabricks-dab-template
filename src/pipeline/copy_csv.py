import shutil
import sys

files_path, catalog = sys.argv[1], sys.argv[2]
src = f"{files_path}/src/data/sample_visits.csv"
dst = f"/Volumes/{catalog}/bronze/raw_files/sample_visits.csv"
shutil.copyfile(src, dst)
print(f"copied {src} -> {dst}")
