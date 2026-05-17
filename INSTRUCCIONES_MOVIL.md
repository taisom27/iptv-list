# Limpiar descargas pesadas del móvil

## Opción A — Con el script (requiere Termux en Android)

### 1. Instala Termux
Descarga **Termux** desde F-Droid (recomendado) o la Play Store.

### 2. Da permiso de almacenamiento
Dentro de Termux ejecuta:
```bash
termux-setup-storage
```
Acepta el permiso cuando el móvil lo pida.

### 3. Descarga y ejecuta el script
```bash
# Descarga el script
curl -O https://raw.githubusercontent.com/taisom27/iptv-list/main/limpiar_descargas.sh

# Dale permisos de ejecución
chmod +x limpiar_descargas.sh

# Ejecuta (busca archivos > 50 MB en Descargas)
bash limpiar_descargas.sh /sdcard/Download 50

# O con otro tamaño mínimo, por ejemplo 100 MB:
bash limpiar_descargas.sh /sdcard/Download 100
```

---

## Opción B — Manual, sin instalar nada

### Android (gestor de archivos)
1. Abre **Archivos** (o tu gestor de archivos).
2. Ve a **Descargas**.
3. Pulsa el icono de ordenar → ordena por **tamaño** (de mayor a menor).
4. Selecciona los archivos que no necesites y bórralos.

### Google Archivos (app gratuita de Google)
1. Instala **Archivos de Google** desde Play Store.
2. En la pestaña **Limpiar** te muestra automáticamente archivos grandes, duplicados y APKs viejos.
3. Toca **Seleccionar archivos** y borra lo que no necesites.

---

## Tipos de archivos típicamente pesados en Descargas
| Extensión | Tipo            | ¿Se puede borrar? |
|-----------|-----------------|-------------------|
| `.mp4` `.mkv` `.avi` | Vídeos | Sí, si ya los viste |
| `.zip` `.rar` `.7z`  | Comprimidos | Sí, si ya los descomprimiste |
| `.apk`               | Instaladores   | Sí, si la app ya está instalada |
| `.pdf` `.epub`       | Documentos     | Solo si tienes copia |
| `.iso`               | Imágenes disco | Casi siempre sí |
