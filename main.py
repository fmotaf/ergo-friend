"""Ponto de entrada principal da aplicação Ergo-Friend."""

import argparse
import multiprocessing
import os
import sys
import traceback


def _configure_frozen_stdio() -> None:
    """Evita erro de escrita em print() quando executado como .exe windowed (console=False)."""
    if getattr(sys, "frozen", False):
        if sys.stdout is None:
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
        if sys.stderr is None:
            sys.stderr = open(os.devnull, "w", encoding="utf-8")


def main():
    multiprocessing.freeze_support()
    _configure_frozen_stdio()

    from gui.app_window import ErgoFriendApp

    parser = argparse.ArgumentParser(
        description="Ergo-Friend — Monitor de Ergonomia e Postura via Webcam (UNIFACS A3)"
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Índice da câmera/webcam a utilizar (padrão: 0)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  ERGO-FRIEND — Monitor de Ergonomia e Postura (A3)")
    print("  Ciência da Computação — UNIFACS")
    print("=" * 60)
    print(f"Iniciando interface gráfica com webcam no índice {args.camera}...")

    app = ErgoFriendApp(camera_index=args.camera)
    app.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        if getattr(sys, "frozen", False):
            log_path = os.path.join(os.path.dirname(os.path.abspath(sys.executable)), "ergo_friend_error.log")
            with open(log_path, "w", encoding="utf-8") as f:
                traceback.print_exc(file=f)
        raise
