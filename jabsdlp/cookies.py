import glob
import os
import tempfile

PREFIJO_TEMPORAL = 'jabsdlp_cookies_'
HTTP_ONLY = '#HttpOnly_'


def normalize_netscape_cookie_file(cookies_path):
    with open(cookies_path, 'r', encoding='utf-8-sig', errors='replace') as origen:
        normalized = tempfile.NamedTemporaryFile(
            delete=False, prefix=PREFIJO_TEMPORAL, suffix='.txt', mode='w', encoding='utf-8')
        try:
            with normalized:
                normalized.write('# Netscape HTTP Cookie File\n')
                for line in origen:
                    raw_line = line.rstrip('\r\n')
                    http_only = raw_line.startswith(HTTP_ONLY)
                    if raw_line.startswith('#') and not http_only:
                        continue
                    parts = raw_line.removeprefix(HTTP_ONLY).split('\t')
                    if len(parts) != 7:
                        continue
                    domain, include_subdomains, path, secure, expiration, name, value = parts
                    if domain.startswith('.') and include_subdomains.upper() == 'FALSE':
                        include_subdomains = 'TRUE'
                    elif not domain.startswith('.') and include_subdomains.upper() == 'TRUE':
                        domain = '.' + domain
                    normalized.write((HTTP_ONLY if http_only else '') + '\t'.join(
                        [domain, include_subdomains, path, secure, expiration, name, value]) + '\n')
        except BaseException:
            borrar_temporal(normalized.name)
            raise
        return normalized.name


NAVEGADORES = ('firefox', 'chrome', 'edge', 'brave', 'opera', 'vivaldi', 'chromium')


def opciones_cookies(ajustes):
    """Devuelve (opciones_ytdlp, archivo_temporal). El temporal se borra con borrar_temporal()."""
    modo = ajustes.get('cookies_modo')
    if modo == 'archivo':
        ruta = ajustes.get('cookies_archivo')
        if not ruta or not os.path.isfile(ruta):
            raise FileNotFoundError('No se encuentra el archivo de cookies configurado en Ajustes.')
        temporal = normalize_netscape_cookie_file(ruta)
        return {'cookiefile': temporal}, temporal
    if modo == 'navegador':
        navegador = ajustes.get('cookies_navegador')
        if navegador in NAVEGADORES:
            return {'cookiesfrombrowser': (navegador, None, None, None)}, None
    return {}, None


def borrar_temporal(ruta):
    if ruta and os.path.exists(ruta):
        try:
            os.unlink(ruta)
        except OSError:
            pass


def limpiar_temporales_huerfanos():
    """Borra copias de cookies que hubieran quedado en %TEMP% si la app se cerró de golpe."""
    for ruta in glob.glob(os.path.join(tempfile.gettempdir(), PREFIJO_TEMPORAL + '*.txt')):
        borrar_temporal(ruta)
