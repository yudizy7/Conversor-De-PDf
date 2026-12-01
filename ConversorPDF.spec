# Python | ConversorPDF.spec | PyInstaller 6.16 | Windows x64
import os
import sys
from pathlib import Path

raiz = Path(SPECPATH)
icone = raiz / "conversor.ico"
pastas_vc = [Path(sys.base_prefix), Path(os.environ["SystemRoot"]) / "System32"]
if os.environ.get("VC_REDIST_DIR"):
    pastas_vc.insert(0, Path(os.environ["VC_REDIST_DIR"]))
runtime = next((p / "MSVCP140.dll" for p in pastas_vc if (p / "MSVCP140.dll").is_file()), None)
if runtime is None:
    raise SystemExit("Instale o Microsoft Visual C++ Redistributable x64 ou configure VC_REDIST_DIR.")

analise = Analysis(
    [str(raiz / "conversor_pdf.py")],
    binaries=[(str(runtime), ".")],
    datas=[(str(icone), "."), (str(raiz / "LICENSE"), "."),
           (str(raiz / "licencas"), "licencas")],
)
executavel = EXE(
    PYZ(analise.pure), analise.scripts, analise.binaries, analise.datas, [],
    name="ConversorPDF", console=False, icon=str(icone), upx=False,
)
