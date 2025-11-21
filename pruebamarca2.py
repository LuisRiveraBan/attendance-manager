import os
import sys
import time
import csv
import argparse
from datetime import datetime, date
from typing import List, Optional, Tuple

# ZKTeco / Google
from zk import ZK
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# ============================ Utiles de paths ============================
def app_dir() -> str:
    # carpeta donde corre el .py o el .exe
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

# ============================ Config por defecto ============================
DEFAULT_GOOGLE_SHEET_NAME = 'Marcaciones'     # Hoja para leer "seguimiento1"
DEFAULT_TIMEOUT = 15
DEFAULT_RETRIES = 2
DEFAULT_EXPORT_DIR = 'exports'

# ============================ Fechas ============================
def parse_fecha(s: str) -> date:
    """
    Intenta DD/MM/YYYY o YYYY-MM-DD.
    Lanza ValueError si no puede.
    """
    s = s.strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    raise ValueError(f"Formato de fecha inválido: '{s}'. Usa DD/MM/YYYY o YYYY-MM-DD")

def pedir_fecha(prompt: str, default: Optional[date] = None) -> date:
    while True:
        val = input(f"{prompt} ({'ENTER para ' + default.strftime('%d/%m/%Y') if default else 'DD/MM/YYYY'}): ").strip()
        if not val and default:
            return default
        try:
            return parse_fecha(val)
        except Exception as e:
            print("   ", e)

# ============================ IPs ============================
def parse_ips(ips_str: str) -> List[str]:
    """
    Acepta: '10.0.0.1,10.0.0.2' o separadas por espacio/nueva línea.
    """
    raw = [p.strip() for p in ips_str.replace('\n', ',').replace(' ', ',').split(',')]
    return [p for p in raw if p]

def pedir_ips() -> List[str]:
    print("Ingresa una o varias IPs de relojes ZKTeco. Ejemplos:")
    print("  10.64.53.20")
    print("  10.64.53.20,10.64.64.20")
    while True:
        s = input("IPs: ").strip()
        ips = parse_ips(s)
        if ips:
            return ips
        print("   Debes ingresar al menos una IP válida.")

# ============================ Sistema ============================
def hacer_ping(ip: str) -> bool:
    """
    Windows: -n 1 ; Linux/Mac: -c 1
    """
    flag = "-n" if os.name == "nt" else "-c"
    # redirige salida a nulo
    null = "nul" if os.name == "nt" else "/dev/null"
    return os.system(f"ping {flag} 1 {ip} > {null} 2>&1") == 0

# ============================ ZKTeco ============================
def obtener_marcaciones_por_ip(ip_reloj: str, fecha_ini: date, fecha_fin: date,
                               timeout: int, retries: int) -> Optional[List[List[str]]]:
    """Conecta al reloj ZKTeco y devuelve registros filtrados por rango de fechas."""
    print(f"\n🔍 Conectando con el reloj {ip_reloj}...")
    if fecha_ini > fecha_fin:
        print(f"⚠️  Rango inválido: inicio({fecha_ini}) > fin({fecha_fin})")
        return None

    print(f"📅 Rango: {fecha_ini} a {fecha_fin}")
    zk = ZK(ip_reloj, port=4370, timeout=timeout)

    for intento in range(1, retries + 1):
        print(f"🔁 Intento {intento}/{retries}...")
        try:
            conn = zk.connect()
            conn.disable_device()

            attendance = conn.get_attendance() or []
            print(f"📊 {ip_reloj}: {len(attendance)} registros crudos.")

            conn.enable_device()
            conn.disconnect()

            filas = []
            for record in attendance:
                try:
                    ts = record.timestamp  # datetime
                    if fecha_ini <= ts.date() <= fecha_fin:
                        filas.append([
                            ip_reloj,
                            record.user_id,
                            getattr(record, 'user_name', 'Desconocido'),
                            ts.strftime('%Y-%m-%d %H:%M:%S')
                        ])
                except Exception:
                    # ignora registros corruptos
                    continue

            print(f"📄 {ip_reloj}: {len(filas)} registros en el rango.")
            return filas

        except Exception as e:
            print(f"[ERROR] {ip_reloj} intento {intento}: {type(e).__name__} - {e}")
            time.sleep(3)

    print(f"[ERROR] No se pudo conectar a {ip_reloj} tras {retries} intentos.")
    return None

# ============================ Google Sheets ============================
def autorizar_gspread(cred_path: str):
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name(cred_path, scope)
    return gspread.authorize(creds)

def actualizar_hoja_seguimiento(client, sheet_name: str, ip: str, mensaje: str):
    """Actualiza columnas C (estado) y D (fecha) en 'seguimiento1'."""
    try:
        hoja_seguimiento = client.open(sheet_name).worksheet("seguimiento1")
        data = hoja_seguimiento.get_all_values()
        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        for i, fila in enumerate(data):
            if len(fila) > 1 and fila[1].strip() == ip.strip():
                fila_idx = i + 1
                hoja_seguimiento.update_cell(fila_idx, 3, mensaje)     # C: estado
                hoja_seguimiento.update_cell(fila_idx, 4, fecha_actual) # D: fecha
                print(f"📝 Seguimiento {ip}: {mensaje} - {fecha_actual}")
                return
        print(f"⚠️  IP {ip} no encontrada en 'seguimiento1'.")
    except Exception as e:
        print(f"[ERROR] Actualizando seguimiento {ip}: {e}")

# ============================ Exportadores ============================
def exportar_csv_y_xlsx(filas: List[List[str]], export_dir: str, base_name='Marcaciones') -> Tuple[Optional[str], Optional[str]]:
    """Exporta CSV (siempre) y XLSX (si hay pandas/openpyxl)."""
    if not filas:
        print("ℹ️ No hay filas para exportar.")
        return None, None

    os.makedirs(export_dir, exist_ok=True)
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_path = os.path.join(export_dir, f'{base_name}_{ts}.csv')
    xlsx_path = os.path.join(export_dir, f'{base_name}_{ts}.xlsx')

    headers = ['ip', 'user_id', 'user_name', 'timestamp']

    # CSV con BOM para Excel
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(filas)
    print(f"💾 CSV exportado: {csv_path}")

    # XLSX si hay pandas/openpyxl
    try:
        import pandas as pd
        df = pd.DataFrame(filas, columns=headers)
        df.to_excel(xlsx_path, index=False)
        print(f"💾 XLSX exportado: {xlsx_path}")
    except Exception as e:
        print(f"⚠️ XLSX no generado (pandas/openpyxl faltan o error): {e}")
        xlsx_path = None

    return csv_path, xlsx_path

# ============================ CLI / Main ============================
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Extractor de marcaciones ZKTeco con exportación local y actualización de seguimiento."
    )
    p.add_argument("--ips", help="IPs separadas por coma o espacio. Ej: 10.64.53.20,10.64.64.20")
    p.add_argument("--desde", help="Fecha inicio (DD/MM/YYYY o YYYY-MM-DD)")
    p.add_argument("--hasta", help="Fecha fin (DD/MM/YYYY o YYYY-MM-DD)")
    p.add_argument("--export-dir", default=DEFAULT_EXPORT_DIR, help=f"Carpeta de exportación (default: {DEFAULT_EXPORT_DIR})")
    p.add_argument("--sheet-name", default=DEFAULT_GOOGLE_SHEET_NAME, help=f"Nombre del Google Sheet (default: {DEFAULT_GOOGLE_SHEET_NAME})")
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help=f"Timeout ZKTeco (s) (default: {DEFAULT_TIMEOUT})")
    p.add_argument("--retries", type=int, default=DEFAULT_RETRIES, help=f"Reintentos conexión (default: {DEFAULT_RETRIES})")
    p.add_argument("--no-ping", action="store_true", help="No validar ping antes de conectar")
    return p

def main():
    parser = build_parser()
    args = parser.parse_args()

    # Resolver credentials.json en la misma carpeta del exe/py
    cred_path = os.path.join(app_dir(), "credentials.json")
    if not os.path.exists(cred_path):
        print(f"[ERROR] No se encontró credentials.json junto al ejecutable: {cred_path}")
        sys.exit(1)

    # === IPs ===
    if args.ips:
        ips = parse_ips(args.ips)
    else:
        print("\n--- Modo interactivo ---")
        ips = pedir_ips()

    # === Fechas ===
    hoy = date.today()
    default_ini = date(hoy.year, 1, 1)
    fecha_ini = parse_fecha(args.desde) if args.desde else pedir_fecha("Fecha inicio", default_ini)
    fecha_fin = parse_fecha(args.hasta) if args.hasta else pedir_fecha("Fecha fin", hoy)

    # === Google Auth ===
    try:
        client = autorizar_gspread(cred_path)
    except Exception as e:
        print(f"[ERROR] Autorizando Google: {e}")
        sys.exit(1)

    todas = []
    for ip in ips:
        if not args.no_ping:
            if not hacer_ping(ip):
                actualizar_hoja_seguimiento(client, args.sheet_name, ip, "no se logró conexión")
                print(f"[ERROR] Ping falló {ip}")
                continue

        registros = obtener_marcaciones_por_ip(
            ip_reloj=ip,
            fecha_ini=fecha_ini,
            fecha_fin=fecha_fin,
            timeout=args.timeout,
            retries=args.retries
        )

        if registros:
            actualizar_hoja_seguimiento(client, args.sheet_name, ip, "copiado")
            todas.extend(registros)
            print(f"[OK] {ip}: {len(registros)} registros listos para exportación local.")
        else:
            actualizar_hoja_seguimiento(client, args.sheet_name, ip, "sin datos o error")
            print(f"⚠️ {ip}: sin marcaciones en el rango o error de conexión.")
        time.sleep(1)

    csv_path, xlsx_path = exportar_csv_y_xlsx(todas, args.export_dir, 'Marcaciones')

    print("\n[OK] Proceso finalizado.")
    if csv_path:  print(f"📁 CSV:  {csv_path}")
    if xlsx_path: print(f"📁 XLSX: {xlsx_path}")

if __name__ == "__main__":
    main()
