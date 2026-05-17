#!/usr/bin/env bash
# Limpia archivos pesados de la carpeta de Descargas
# Uso: bash limpiar_descargas.sh [directorio] [tamaño_min_MB]
# Ejemplo: bash limpiar_descargas.sh /sdcard/Download 50

set -euo pipefail

DIRECTORIO="${1:-/sdcard/Download}"
MIN_MB="${2:-50}"
MIN_KB=$(( MIN_MB * 1024 ))

if [ ! -d "$DIRECTORIO" ]; then
    echo "Error: el directorio '$DIRECTORIO' no existe."
    exit 1
fi

echo "========================================"
echo "  Limpiador de archivos pesados"
echo "========================================"
echo "Directorio : $DIRECTORIO"
echo "Tamaño min : ${MIN_MB} MB"
echo ""

# Buscar y listar archivos por tamaño (descendente)
ARCHIVOS=$(find "$DIRECTORIO" -maxdepth 3 -type f -size +${MIN_KB}k 2>/dev/null \
    | xargs -I{} du -sh {} 2>/dev/null \
    | sort -rh)

if [ -z "$ARCHIVOS" ]; then
    echo "No se encontraron archivos mayores de ${MIN_MB} MB."
    exit 0
fi

echo "Archivos encontrados (tamaño > ${MIN_MB} MB):"
echo "----------------------------------------"
echo "$ARCHIVOS"
echo "----------------------------------------"

TOTAL=$(echo "$ARCHIVOS" | awk '{print $2}' | xargs du -sch 2>/dev/null | tail -1 | cut -f1)
echo "Espacio total ocupado: $TOTAL"
echo ""

read -r -p "¿Quieres ver opciones para borrar? (s/N): " RESPUESTA
if [[ "${RESPUESTA,,}" != "s" ]]; then
    echo "Cancelado. No se borró nada."
    exit 0
fi

echo ""
echo "Opciones:"
echo "  1) Borrar TODOS los archivos listados"
echo "  2) Borrar por extensión (ej: mp4, zip, apk)"
echo "  3) Cancelar"
read -r -p "Elige (1/2/3): " OPCION

case "$OPCION" in
    1)
        read -r -p "¿Seguro? Esto es IRREVERSIBLE. Escribe 'confirmar': " CONF
        if [[ "$CONF" == "confirmar" ]]; then
            find "$DIRECTORIO" -maxdepth 3 -type f -size +${MIN_KB}k -delete 2>/dev/null
            echo "Hecho. Archivos eliminados."
        else
            echo "Cancelado."
        fi
        ;;
    2)
        read -r -p "Extensión a borrar (sin punto, ej: mp4): " EXT
        LISTA=$(find "$DIRECTORIO" -maxdepth 3 -type f -iname "*.${EXT}" -size +${MIN_KB}k 2>/dev/null)
        if [ -z "$LISTA" ]; then
            echo "No hay archivos .${EXT} mayores de ${MIN_MB} MB."
        else
            echo "Se borrarán:"
            echo "$LISTA"
            read -r -p "¿Confirmar? (s/N): " CONF2
            if [[ "${CONF2,,}" == "s" ]]; then
                find "$DIRECTORIO" -maxdepth 3 -type f -iname "*.${EXT}" -size +${MIN_KB}k -delete 2>/dev/null
                echo "Hecho."
            else
                echo "Cancelado."
            fi
        fi
        ;;
    *)
        echo "Cancelado."
        ;;
esac
