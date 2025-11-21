import PyInstaller.__main__
import os

# Obtener la ruta actual
current_dir = os.path.dirname(os.path.abspath(__file__))

# Configurar los archivos y opciones para PyInstaller
PyInstaller.__main__.run([
    'pruebamarca2.py',
    '--onefile',
    '--name=MarcacionesZKTeco',
    '--add-data=credentials.json;.',
    '--icon=NONE',
    '--noconsole',
    '--clean',
    f'--distpath={os.path.join(current_dir, "dist")}',
    f'--workpath={os.path.join(current_dir, "build")}',
    f'--specpath={current_dir}',
]) 