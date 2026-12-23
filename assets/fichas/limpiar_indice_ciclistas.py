
import json
import shutil
import unicodedata
from pathlib import Path
from datetime import datetime

ARCHIVO_INDICE = Path("ciclistas_index.json")


def normalizar(texto):
    """Ignora mayúsculas, minúsculas y tildes."""
    texto = str(texto).strip().casefold()
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


# Especialidades: valor normalizado -> resultado
MAPA_ESPECIALIDADES = {
    "carretera": None,
    "ruta": None,
    "clasicomano": "clasicómano",
    "contrarreloj": "contrarrelojista",
    "gc": "vueltómano",
    "montana": "escalador",
    "sprint": "sprinter"
}

# Carreras ganadas que deben eliminarse
CARRERAS_ELIMINAR = {
    "dinamarca cri",
    "eslovaquia cri",
    "eslovaquia en ruta",
    "European Championship Itt Mj",
    "European Championship Mu",
    "European Championships Mu",
    "Campeonato Europeo Contrarreloj Júnior",
    "Uci World Championships Itt Mj",
    "Mundial contrarreloj júnior",
    "Uci World Championships Mj",
    "Mundial en ruta júnior",
    "World Championship Ttt",
    "Mundial contrarreloj por equipos",
    "World Championship Mixed Relay Ttt",
    "Mundial contrarreloj por equipos mixtos",
    "World Championships Itt U23",
    "Mundial contrarreloj Sub-23",
    "World Championships U23",
    "Mundial en ruta Sub-23",
    "World Championships Road Race Amateurs",
    "Mundial en ruta amateur",
    "World-Championship-Ttt"
}

# Carreras ganadas que deben cambiar de nombre
MAPA_CARRERAS = {
    "mundial ruta": "Mundial en Ruta",
    "Campeonato Mundial": "Mundial en Ruta",
    "Ciclismo en Ruta":"Mundial en Ruta",
    "JJOO Contrarreloj":"JJ.OO. (Contrarreloj)",
    "JJOO. Contrarreloj":"JJ.OO. (Contrarreloj)",
    "Juegos Olímpicos":"JJ.OO. (Ruta)",
    "JJ. OO. (Ruta)":"JJ.OO. (Ruta)",
    "Olympic Games":"JJ.OO. (Ruta)",
    "Uec Road European Championships Itt":"Europeo contrarreloj",
    "Uec Road European Championships Me":"Europeo en ruta",
    "World Championship":"Mundial en Ruta",
    "Campeonato Europeo en ruta":"Europeo en ruta",
    "Campeonato Europeo contrarreloj":"Europeo contrarreloj"
}


def limpiar_lista(lista, mapa, eliminaciones=None):
    """Limpia una lista, transforma valores y elimina duplicados."""
    resultado = []
    valores_vistos = set()
    cambios = 0

    # Normalizar también las claves de los diccionarios y eliminaciones.
    mapa_normalizado = {
        normalizar(clave): valor
        for clave, valor in mapa.items()
    }

    eliminaciones_normalizadas = {
        normalizar(valor)
        for valor in (eliminaciones or set())
    }

    for valor in lista:
        clave = normalizar(valor)

        # Eliminar valores no deseados.
        if clave in eliminaciones_normalizadas:
            cambios += 1
            continue

        # Aplicar equivalencias.
        if clave in mapa_normalizado:
            nuevo_valor = mapa_normalizado[clave]

            if nuevo_valor is None:
                cambios += 1
                continue
        else:
            nuevo_valor = valor.strip() if isinstance(valor, str) else valor

        # Evitar duplicados después de las conversiones.
        clave_nueva = normalizar(nuevo_valor)

        if clave_nueva in valores_vistos:
            cambios += 1
            continue

        if nuevo_valor != valor:
            cambios += 1

        valores_vistos.add(clave_nueva)
        resultado.append(nuevo_valor)

    return resultado, cambios


def limpiar_indice():
    if not ARCHIVO_INDICE.exists():
        print(f"Error: No existe {ARCHIVO_INDICE}")
        return

    try:
        with open(ARCHIVO_INDICE, "r", encoding="utf-8") as f:
            ciclistas = json.load(f)

        if not isinstance(ciclistas, list):
            print("Error: El índice no contiene una lista de ciclistas.")
            return

        # Crear copia de seguridad
        fecha = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        archivo_backup = ARCHIVO_INDICE.with_name(
            f"{ARCHIVO_INDICE.stem}_backup_{fecha}.json"
        )
        shutil.copy2(ARCHIVO_INDICE, archivo_backup)

        total_especialidades = 0
        total_carreras = 0
        ciclistas_modificados = 0

        for ciclista in ciclistas:
            if not isinstance(ciclista, dict):
                continue

            cambios_ciclista = 0

            # Limpiar especialidades
            especialidades = ciclista.get("especialidad")

            if isinstance(especialidades, list):
                nuevas, cambios = limpiar_lista(
                    especialidades,
                    MAPA_ESPECIALIDADES
                )
                ciclista["especialidad"] = nuevas
                total_especialidades += cambios
                cambios_ciclista += cambios

            # Limpiar carreras ganadas
            carreras = ciclista.get("carreras_ganadas")

            if isinstance(carreras, list):
                nuevas, cambios = limpiar_lista(
                    carreras,
                    MAPA_CARRERAS,
                    CARRERAS_ELIMINAR
                )
                ciclista["carreras_ganadas"] = nuevas
                total_carreras += cambios
                cambios_ciclista += cambios

            if cambios_ciclista:
                ciclistas_modificados += 1

        # Guardar mediante archivo temporal
        archivo_temporal = ARCHIVO_INDICE.with_suffix(".tmp")

        with open(archivo_temporal, "w", encoding="utf-8") as f:
            json.dump(ciclistas, f, ensure_ascii=False, indent=4)
            f.write("\n")

        archivo_temporal.replace(ARCHIVO_INDICE)

        print("\n--- LIMPIEZA COMPLETADA ---")
        print(f"Ciclistas modificados: {ciclistas_modificados}")
        print(f"Cambios en especialidades: {total_especialidades}")
        print(f"Cambios en carreras ganadas: {total_carreras}")
        print(f"Copia de seguridad: {archivo_backup}")

    except Exception as e:
        print(f"Error durante la limpieza: {e}")


if __name__ == "__main__":
    limpiar_indice()
