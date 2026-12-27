"""La interfaz no tiene compilación: un error de sintaxis en un .js (p. ej. un apóstrofo sin escapar en i18n.js)
rompería la app entera. Se comprueban todos con Node, si está instalado."""
import glob
import os
import shutil
import subprocess

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVOS = [f for f in glob.glob(os.path.join(RAIZ, 'ui', '*.js'))] + \
    glob.glob(os.path.join(RAIZ, 'android', 'app', 'src', 'main', 'assets', 'android', '*.js'))


@pytest.mark.skipif(not shutil.which('node'), reason='Node no está instalado')
@pytest.mark.parametrize('ruta', ARCHIVOS, ids=os.path.basename)
def test_js_sin_errores_de_sintaxis(ruta):
    codigo = "new Function(require('fs').readFileSync(process.argv[1], 'utf8'))"
    r = subprocess.run(['node', '-e', codigo, ruta], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stderr[-800:]


@pytest.mark.skipif(not shutil.which('node'), reason='Node no está instalado')
def test_selector_ytdlp_espera_a_que_termine_la_actualizacion():
    codigo = r"""
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const nodos = new Map();
const nodo = selector => {
  if (!nodos.has(selector)) nodos.set(selector, {
    dataset: {}, classList: { toggle() {}, contains: () => true }, textContent: 'v1.8.0',
    firstElementChild: { style: {} }, addEventListener() {},
  });
  return nodos.get(selector);
};
const botones = ['estable', 'nightly'].map(canal => Object.assign(nodo(canal), { dataset: { canal } }));
const clics = [];
const contexto = vm.createContext({
  assert, botones,
  pulsar: boton => clics[0]({ target: { closest: selector => selector.includes('[data-canal]') ? boton : null } }),
  document: {
    querySelector: nodo, querySelectorAll: selector => selector === '#aj-ytdlp-canal button' ? botones : [],
    addEventListener: (evento, fn) => { if (evento === 'click') clics.push(fn); },
  },
  window: { addEventListener() {}, matchMedia: () => ({ addEventListener() {} }) },
});
const app = fs.readFileSync(process.argv[1], 'utf8');
vm.runInContext(app.slice(0, app.lastIndexOf('\nhidratarIconos();')), contexto);
vm.runInContext(`
(async () => {
  let guardados = 0, consultas = 0;
  const y = { tarea: { estado: 'descargando', progreso: 0.4, mensaje: 'Descargando Nightly' } };
  S.ajustes = { ytdlp_canal: 'nightly' };
  S.herr = { ytdlp: y };
  pintarEstado = pintarAjustes = () => pintarYtdlp(y);
  refrescarHerramientas = () => {};
  toast = () => {};
  API = {
    guardar_ajustes: async cambios => { guardados++; return { ...S.ajustes, ...cambios }; },
    buscar_ytdlp: async () => { consultas++; return S.herr; },
  };
  pintarYtdlp(y);
  await pulsar(botones[0]);
  assert.equal(S.ajustes.ytdlp_canal, 'nightly');
  assert.equal(guardados, 0);
  assert.equal(consultas, 0);
  assert.ok(botones.every(b => b.disabled));
  y.tarea = { estado: 'listo' };
  pintarYtdlp(y);
  assert.ok(botones.every(b => !b.disabled));
  const cambio = pulsar(botones[0]);
  assert.ok(botones.every(b => b.disabled));
  await pulsar(botones[1]);
  await cambio;
  assert.equal(S.ajustes.ytdlp_canal, 'estable');
  assert.equal(guardados, 1);
  assert.equal(consultas, 1);
})()
`, contexto).catch(error => { console.error(error); process.exitCode = 1; });
"""
    ruta = os.path.join(RAIZ, 'ui', 'app.js')
    r = subprocess.run(['node', '-e', codigo, ruta], capture_output=True, text=True, encoding='utf-8')
    assert r.returncode == 0, r.stderr
