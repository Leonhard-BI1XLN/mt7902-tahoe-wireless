"""Assemble the MT7902 kexts into a new folder. Requires macOS and Python 3."""
import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
PACKAGES = [
    ("WTLWireless", "v0.15.0-24H241", "WTLWireless-24H241-v0.15.0.zip",
     "578f78e202a0cb9299573933fd79e240ffc500152135946851b251ce4e2bd18d"),
    ("SimpleMtkBtFw", "v1.1.1", "SimpleMtkBtFw-1.1.1-RELEASE-AllInOne.zip",
     "0018fcf9eb48c0661af1f8e8cc9f594152788c2fbad531be97854e381ed04271"),
]


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def fetch(folder, archives):
    result = []
    for repo, tag, name, digest in PACKAGES:
        if archives:
            file = archives / name
        else:
            file = folder / name
            url = f"https://github.com/jigyanshu-codes/{repo}/releases/download/{tag}/{name}"
            with urllib.request.urlopen(url, timeout=90) as response, file.open("wb") as out:
                shutil.copyfileobj(response, out)
        if sha(file) != digest:
            raise RuntimeError(f"Upstream archive checksum mismatch: {name}")
        result.append(file)
    return result


def assemble(output, archives):
    if output.exists():
        raise FileExistsError(f"Choose a new destination: {output}")
    expected = json.loads((ROOT / "expected.json").read_text())
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        tmp = Path(tmp)
        stage = tmp / "Kexts"
        wifi, bt = fetch(tmp, archives)
        with zipfile.ZipFile(wifi) as wz, zipfile.ZipFile(bt) as bz:
            for name, digest in expected.items():
                dest = stage / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                if name.startswith("WTLWireless.kext/"):
                    patch = ROOT / "patches" / name
                    if patch.is_file():
                        shutil.copyfile(patch, dest)
                    else:
                        original = tmp / "original"
                        original.write_bytes(wz.read(name))
                        subprocess.run(["/usr/bin/bspatch", original, dest,
                                        patch.with_suffix(".bsdiff")], check=True)
                else:
                    data = bz.read("SimpleMtkBtFw-1.1.1-RELEASE-AllInOne/Kexts/" + name)
                    if name == "SimpleMtkBtFw.kext/Contents/Info.plist":
                        info = plistlib.loads(data)
                        match = info["IOKitPersonalities"]["SimpleMtkBtFw_MT7902_13d3_3579"].copy()
                        match["idProduct"] = 0x3596
                        info["IOKitPersonalities"] = {"SimpleMtkBtFw_MT7902_13d3_3596": match}
                        data = plistlib.dumps(info, sort_keys=False)
                    dest.write_bytes(data)
                if "/MacOS/" in name:
                    dest.chmod(0o755)
                if sha(dest) != digest:
                    raise RuntimeError(f"Assembled file checksum mismatch: {name}")
        stage.rename(output)
    print(f"Verified {len(expected)} driver files in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "Kexts")
    parser.add_argument("--archives", type=Path, help="Folder containing both pinned upstream ZIPs")
    args = parser.parse_args()
    assemble(args.out.resolve(), args.archives)
