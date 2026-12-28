#Añado palmares si el ciclista tiene archivo .txt con su palmares

import json
import re
from pathlib import Path

# Directorios de trabajo
CARPETA_TXT_PALMARES = Path("./ciclistas/palmares")
CARPETA_CICLISTAS = Path("./ciclistas/nuevos_ciclistas")



def parsear_texto_palmares(contenido_txt):
    """
    Convierte el palmarés en un diccionario por años.
    Conserva posiciones y separa etapas y clasificaciones adicionales.
    """

    palmares_dict = {}
    anio_actual = None

    def limpiar_texto(texto):
        texto = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', texto)
        texto = texto.replace("**", "").replace("__", "")
        texto = texto.replace("*", "").replace("_", "")
        return texto.strip(" ,.-")

    def nombre_carrera(texto):
        return re.sub(
            r'^\d+\s*(?:\.º|\.ª|º|ª|°)\s+en\s+(?:el|la|los|las)\s+',
            '',
            texto,
            flags=re.IGNORECASE
        ).strip()

    for linea in contenido_txt.splitlines():
        linea = limpiar_texto(linea)

        if not linea:
            continue

        linea = linea.lstrip("- ").strip()

        if linea.lower() in ("palmarés", "palmares"):
            continue

        if re.fullmatch(r"\d{4}", linea):
            anio_actual = linea
            palmares_dict.setdefault(anio_actual, [])
            continue

        if not anio_actual:
            continue

        # Detectar "más N etapas" y posibles logros adicionales.
        coincidencia = re.search(
            r',?\s*más\s+(\d+)\s+etapas?(.*)$',
            linea,
            flags=re.IGNORECASE
        )

        if coincidencia:
            numero_etapas = int(coincidencia.group(1))
            logro_principal = linea[:coincidencia.start()].strip(" ,")
            adicionales = coincidencia.group(2).strip()

            if logro_principal:
                palmares_dict[anio_actual].append(logro_principal)

                carrera = nombre_carrera(logro_principal)

                palabra_etapa = "etapa" if numero_etapas == 1 else "etapas"

                palmares_dict[anio_actual].append(
                    f"{numero_etapas} {palabra_etapa} - {carrera}"
                )

            # Procesar otros logros adicionales.
            adicionales = adicionales.strip(" ,.")
            if adicionales:
                adicionales = re.sub(
                    r'^\s*y\s+',
                    '',
                    adicionales,
                    flags=re.IGNORECASE
                )
                if adicionales:
                    palmares_dict[anio_actual].append(
                        adicionales[0].upper() + adicionales[1:]
                    )

        else:
            palmares_dict[anio_actual].append(linea)

    return palmares_dict



def actualizar_palmares_ciclistas():
    if not CARPETA_TXT_PALMARES.exists():
        print(f"Error: La carpeta de textos '{CARPETA_TXT_PALMARES}' no existe.")
        return

    if not CARPETA_CICLISTAS.exists():
        print(f"Error: La carpeta de ciclistas '{CARPETA_CICLISTAS}' no existe.")
        return

    archivos_txt = list(CARPETA_TXT_PALMARES.glob("*.txt"))
    print(f"Se encontraron {len(archivos_txt)} archivos TXT de palmarés.")

    actualizados = 0
    no_encontrados = 0

    for archivo_txt in archivos_txt:
        # El nombre del archivo txt es el id del ciclista (ej. rafal_majka.txt -> id: rafal_majka)
        id_ciclista = archivo_txt.stem
        archivo_json = CARPETA_CICLISTAS / f"{id_ciclista}.json"

        if not archivo_json.exists():
            print(f"Aviso: No se encontró el archivo JSON para '{id_ciclista}' en {archivo_json}")
            no_encontrados += 1
            continue

        try:
            # 1. Leer el contenido del txt del palmarés
            with open(archivo_txt, "r", encoding="utf-8") as f:
                contenido_txt = f.read()

            # 2. Parsear el texto a un diccionario de palmarés estructurado
            nuevo_palmares = parsear_texto_palmares(contenido_txt)

            # 3. Abrir el JSON del ciclista
            with open(archivo_json, "r", encoding="utf-8") as f:
                datos_ciclista = json.load(f)

            # 4. Actualizar o crear el campo palmares
            datos_ciclista["palmares"] = nuevo_palmares

            # 5. Guardar los cambios en el JSON del ciclista manteniendo formato ordenado
            with open(archivo_json, "w", encoding="utf-8") as f:
                json.dump(datos_ciclista, f, ensure_ascii=False, indent=4)

            print(f"-> Palmarés actualizado con éxito para: {id_ciclista}")
            actualizados += 1

        except Exception as e:
            print(f"Error procesando al ciclista {id_ciclista}: {e}")

    print("\n--- PROCESO FINALIZADO ---")
    print(f"Ciclistas actualizados correctamente: {actualizados}")
    print(f"Archivos JSON no encontrados: {no_encontrados}")

if __name__ == "__main__":
    actualizar_palmares_ciclistas()
