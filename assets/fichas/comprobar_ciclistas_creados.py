import os


def comprobar_ciclistas_pendientes():
  # 1. Pedir la lista por consola
  entrada = input(
      "Introduce la lista de ciclistas separados por comas (ej:"
      " tony-gallopin, heinrich-haussler): "
  )

  # 2. Limpiar y separar los nombres
  ciclistas = [c.strip().lower() for c in entrada.split(",") if c.strip()]

  carpeta = "ciclistas"
  pendientes = []

  # Verificar si la carpeta existe
  if not os.path.exists(carpeta):
    print(f"\n[AVISO] La carpeta '{carpeta}' no existe en este directorio.")
    os.makedirs(carpeta)

  print(f"\nBuscando archivos en: {os.path.abspath(carpeta)}")
  print("-" * 50)

  # 3. Comprobar uno por uno adaptando el formato de guion (-) a guion bajo (_)
  for ciclista in ciclistas:
    # Reemplazamos los guiones por guiones bajos para que coincida con "tony_gallopin.json"
    nombre_formateado = ciclista.replace("-", "_")
    nombre_archivo = f"{nombre_formateado}.json"
    ruta_completa = os.path.join(carpeta, nombre_archivo)

    if os.path.isfile(ruta_completa):
      print(f"[OK] Encontrado: {nombre_archivo}")
    else:
      print(f"[FALTA] No existe: {nombre_archivo}")
      # Guardamos el formato original que metiste en la lista
      pendientes.append(ciclista)

  print("-" * 50)

  # 4. Generar el fichero ciclistas_pendientes.txt separados por comas
  nombre_salida = "ciclistas_pendientes.txt"
  contenido_txt = ", ".join(pendientes)

  with open(nombre_salida, "w", encoding="utf-8") as f:
    f.write(contenido_txt)

  # Resumen final
  print("\n--- Proceso completado ---")
  print(f"Total analizados: {len(ciclistas)}")
  print(f"Pendientes (sin JSON): {len(pendientes)}")
  print(f"Archivo generado: {nombre_salida}")


if __name__ == "__main__":
  comprobar_ciclistas_pendientes()