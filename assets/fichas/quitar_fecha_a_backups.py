from pathlib import Path

CARPETA_BACKUPS = Path("ciclistas/ciclistas_backups")

for archivo in CARPETA_BACKUPS.glob("*.json"):
    partes = archivo.stem.rsplit("_", 2)

    if (
        len(partes) == 3
        and len(partes[-2]) == 8
        and len(partes[-1]) == 6
        and partes[-2].isdigit()
        and partes[-1].isdigit()
    ):
        nuevo_nombre = f"{partes[0]}.json"
        destino = archivo.with_name(nuevo_nombre)

        if destino.exists():
            print(f"YA EXISTE, no se modifica: {destino.name}")
            continue

        archivo.rename(destino)
        print(f"{archivo.name} -> {nuevo_nombre}")

print("Proceso terminado.")
