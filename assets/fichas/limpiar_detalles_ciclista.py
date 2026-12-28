
import json
import shutil
import unicodedata
from pathlib import Path
from datetime import datetime

CARPETA_CICLISTAS = Path("ciclistas/nuevos_ciclistas")
CARPETA_BACKUPS = Path("ciclistas/ciclistas_backups")

CAMPOS_RESULTADOS = [
    "resultadosGrandesVueltas",
    "resultadosMonumentos",
    "resultadosMundiales",
    "resultadosVueltasMenores"
]


def normalizar(texto):
    """Ignora mayúsculas, minúsculas y tildes."""
    texto = str(texto).strip().casefold()
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


MAPA_ESPECIALIDADES = {
    "carretera": None,
    "ruta": None,
    "clasicomano": "clasicómano",
    "contrarreloj": "contrarrelojista",
    "gc": "vueltómano",
    "montana": "escalador",
    "sprint": "sprinter"
}


# Añade aquí las equivalencias que quieras aplicar.
# Formato: "nombre antiguo": "nombre nuevo"
MAPA_NOMBRES_CARRERAS = {
    # "Volta a Cataluña": "Volta a Catalunya",
    # "París-Nizaa": "París-Niza",
    "Mundial Ruta": "Mundial en Ruta",
    "Campeonato Mundial": "Mundial en Ruta",
    "Ciclismo en Ruta":"Mundial en Ruta",
    "European Championship Mu": "Campeonato Europeo en Ruta Sub-23",
    "European Championships Mu": "Campeonato Europeo en Ruta Sub-23",
    "European Championship Itt Mj": "Campeonato Europeo Contrarreloj Júnior",
    "JJOO Contrarreloj":"JJ.OO. (Contrarreloj)",
    "JJOO. Contrarreloj":"JJ.OO. (Contrarreloj)",
    "Juegos Olímpicos":"JJ.OO. (Ruta)",
    "Olympic Games":"JJ.OO. (Ruta)",
    "Uci World Championships Itt Mj":"Mundial contrarreloj júnior",
    "Uci World Championships Mj":"Mundial en ruta júnior",
    "Uec Road European Championships Itt":"Campeonato Europeo contrarreloj",
    "Uec Road European Championships Me":"Campeonato Europeo en ruta",
    "World Championship":"Mundial en Ruta",
    "World Championship Ttt":"Mundial contrarreloj por equipos",
    "World Championship Mixed Relay Ttt":"Mundial contrarreloj por equipos mixtos",
    "World Championships Itt U23":"Mundial contrarreloj Sub-23",
    "World Championships U23":"Mundial en ruta Sub-23",
    "World Championships Road Race Amateurs":"Mundial en ruta amateur",
    "World-Championship-Ttt":"Mundial contrarreloj por equipos",
    "Campeonato Europeo en ruta":"Europeo en ruta",
    "Campeonato Europeo contrarreloj":"Europeo contrarreloj"
}


def limpiar_lista(lista, mapa):
    """Limpia una lista, transforma valores y elimina duplicados."""
    resultado = []
    valores_vistos = set()
    cambios = 0

    mapa_normalizado = {
        normalizar(clave): valor
        for clave, valor in mapa.items()
    }

    for valor in lista:
        clave = normalizar(valor)

        if clave in mapa_normalizado:
            nuevo_valor = mapa_normalizado[clave]

            if nuevo_valor is None:
                cambios += 1
                continue
        else:
            nuevo_valor = valor.strip() if isinstance(valor, str) else valor

        clave_nueva = normalizar(nuevo_valor)

        if clave_nueva in valores_vistos:
            cambios += 1
            continue

        if nuevo_valor != valor:
            cambios += 1

        valores_vistos.add(clave_nueva)
        resultado.append(nuevo_valor)

    return resultado, cambios


def limpiar_resultados(resultados):
    """Modifica únicamente el nombre de las carreras."""
    cambios = 0

    if not isinstance(resultados, list):
        return cambios

    for resultado in resultados:
        if not isinstance(resultado, dict):
            continue

        carrera = resultado.get("carrera")

        if not isinstance(carrera, str):
            continue

        clave = normalizar(carrera)

        for nombre_antiguo, nombre_nuevo in MAPA_NOMBRES_CARRERAS.items():
            if clave == normalizar(nombre_antiguo):
                if carrera != nombre_nuevo:
                    resultado["carrera"] = nombre_nuevo
                    cambios += 1
                break

    return cambios


def limpiar_ciclistas():
    if not CARPETA_CICLISTAS.exists():
        print(f"Error: No existe la carpeta {CARPETA_CICLISTAS}")
        return

    archivos = [
        archivo for archivo in CARPETA_CICLISTAS.glob("*.json")
        if archivo.name != "ciclistas_index.json"
    ]

    total_archivos = 0
    total_especialidades = 0
    total_carreras = 0
    errores = 0

    fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    for archivo in archivos:
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                ciclista = json.load(f)

            if not isinstance(ciclista, dict):
                continue

            cambios_archivo = 0

            # Limpiar especialidades
            especialidades = ciclista.get("especialidad")

            if isinstance(especialidades, list):
                nuevas, cambios = limpiar_lista(
                    especialidades,
                    MAPA_ESPECIALIDADES
                )
                ciclista["especialidad"] = nuevas
                total_especialidades += cambios
                cambios_archivo += cambios

            # Limpiar nombres de carreras
            for campo in CAMPOS_RESULTADOS:
                resultados = ciclista.get(campo)
                cambios = limpiar_resultados(resultados)

                total_carreras += cambios
                cambios_archivo += cambios

            # Guardar únicamente si hay cambios
            if cambios_archivo:
                CARPETA_BACKUPS.mkdir(exist_ok=True)

                archivo_backup = CARPETA_BACKUPS / (
                    f"{archivo.stem}_{fecha}.json"
                )
                shutil.copy2(archivo, archivo_backup)

                archivo_temporal = archivo.with_suffix(".tmp")

                with open(archivo_temporal, "w", encoding="utf-8") as f:
                    json.dump(ciclista, f, ensure_ascii=False, indent=4)
                    f.write("\n")

                archivo_temporal.replace(archivo)

                total_archivos += 1

        except Exception as e:
            errores += 1
            print(f"Error en {archivo.name}: {e}")

    print("\n--- LIMPIEZA COMPLETADA ---")
    print(f"Archivos modificados: {total_archivos}")
    print(f"Cambios en especialidades: {total_especialidades}")
    print(f"Cambios en nombres de carreras: {total_carreras}")
    print(f"Errores: {errores}")

    if total_archivos:
        print(f"Copias de seguridad: {CARPETA_BACKUPS}")


if __name__ == "__main__":
    limpiar_ciclistas()
