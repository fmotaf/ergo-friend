"""Script automatizado de build do executável Windows do Ergo-Friend (PyInstaller).

Uso:
    .venv\\Scripts\\python.exe build_exe.py
    .venv\\Scripts\\python.exe build_exe.py --no-zip

Saídas geradas em dist/:
    - dist/ErgoFriend/ErgoFriend.exe  (executável pronto para uso)
    - dist/ErgoFriend-Windows.zip     (pacote pronto para upload em GitHub Release)
"""

import argparse
import os
import shutil
import subprocess
import sys
import time

from vision.pose_detector import DEFAULT_MODEL_FILENAME, MODEL_URL


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SPEC_FILE = os.path.join(PROJECT_ROOT, "ergo_friend.spec")
MODEL_PATH = os.path.join(PROJECT_ROOT, DEFAULT_MODEL_FILENAME)
DIST_APP_DIR = os.path.join(PROJECT_ROOT, "dist", "ErgoFriend")
ZIP_BASE_PATH = os.path.join(PROJECT_ROOT, "dist", "ErgoFriend-Windows")


def ensure_model_present() -> None:
    """Garante que o arquivo pose_landmarker_lite.task está presente antes do empacotamento."""
    if os.path.exists(MODEL_PATH):
        size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
        print(f"[build] Modelo encontrado: {MODEL_PATH} ({size_mb:.2f} MB)")
        return

    import urllib.request

    print(f"[build] Baixando modelo MediaPipe de {MODEL_URL} ...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("[build] Download concluído!")


def build_executable() -> None:
    """Invoca o PyInstaller usando ergo_friend.spec."""
    workpath = os.path.join(PROJECT_ROOT, "build", f"work_{int(time.time())}")
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--workpath",
        workpath,
        SPEC_FILE,
    ]
    print(f"[build] Executando: {' '.join(cmd)}")
    subprocess.run(cmd, cwd=PROJECT_ROOT, check=True)


def package_release_zip() -> str:
    """Compacta dist/ErgoFriend/ em dist/ErgoFriend-Windows.zip para GitHub Release."""
    zip_path = shutil.make_archive(
        base_name=ZIP_BASE_PATH,
        format="zip",
        root_dir=os.path.join(PROJECT_ROOT, "dist"),
        base_dir="ErgoFriend",
    )
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"[build] Pacote Release criado: {zip_path} ({size_mb:.1f} MB)")
    return zip_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera executável Windows do Ergo-Friend.")
    parser.add_argument(
        "--no-zip",
        action="store_true",
        help="Gera apenas dist/ErgoFriend/ sem compactar o arquivo .zip de Release.",
    )
    args = parser.parse_args()

    ensure_model_present()
    build_executable()

    exe_path = os.path.join(DIST_APP_DIR, "ErgoFriend.exe")
    if not os.path.exists(exe_path):
        raise FileNotFoundError(f"Executável não encontrado após o build: {exe_path}")

    print(f"[build] Executável gerado com sucesso: {exe_path}")
    if not args.no_zip:
        package_release_zip()


if __name__ == "__main__":
    main()
