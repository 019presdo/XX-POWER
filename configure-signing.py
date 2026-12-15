#!/usr/bin/env python3
"""Configura assinatura release no projeto Android gerado pelo Capacitor."""
from pathlib import Path
import os
import sys

if len(sys.argv) != 2:
    raise SystemExit("Uso: configure-signing.py CAMINHO_DO_KEYSTORE")

build_file = Path("android/app/build.gradle")
if not build_file.is_file():
    raise SystemExit("Não encontrei android/app/build.gradle")

keystore_path = sys.argv[1]
required = ["KEYSTORE_PASSWORD", "KEY_ALIAS", "KEY_PASSWORD"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    raise SystemExit("Segredos de assinatura ausentes: " + ", ".join(missing))

text = build_file.read_text()
if "signingConfigs" in text and "xxPowerRelease" in text:
    raise SystemExit("A configuração de assinatura já existe; não vou duplicá-la.")

android_marker = "android {"
if android_marker not in text:
    raise SystemExit("Formato inesperado em build.gradle; assinatura não foi alterada.")

signing = f'''android {{\n    signingConfigs {{\n        xxPowerRelease {{\n            storeFile file("{keystore_path}")\n            storePassword System.getenv("KEYSTORE_PASSWORD")\n            keyAlias System.getenv("KEY_ALIAS")\n            keyPassword System.getenv("KEY_PASSWORD")\n        }}\n    }}\n'''
text = text.replace(android_marker, signing, 1)
build_types_pos = text.find("buildTypes {")
if build_types_pos < 0:
    raise SystemExit("Não encontrei buildTypes; assinatura não foi aplicada.")
release_pos = text.find("release {", build_types_pos)
if release_pos < 0:
    raise SystemExit("Não encontrei o bloco release existente; assinatura não foi aplicada.")
insert_at = release_pos + len("release {")
text = text[:insert_at] + "\n            signingConfig signingConfigs.xxPowerRelease" + text[insert_at:]
build_file.write_text(text)
print("Assinatura release configurada sem imprimir senhas.")
