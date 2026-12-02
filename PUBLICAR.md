# Cómo publicar una versión

Estos pasos los hace quien tiene las cuentas de npm y de PyPI de Cumplida. El código ya está listo: las pruebas
corren en cada *push* (pestaña Actions). Nadie más publica.

## Antes de publicar

```sh
git pull
cd js && node --test && cd ..
cd python && python -m unittest discover -s tests && cd ..
python3 herramientas/sincronizar.py --revisar
```

Si cambió la versión, cámbiela en los tres lugares a la vez: `js/package.json`, `python/pyproject.toml` y
`python/src/cfdi_lector/__init__.py` (`__version__`), además de `js/src/index.js` (`VERSION`), `CITATION.cff` y
`CHANGELOG.md`. Revise antes que el nombre `cfdi-lector` siga libre en npm y en PyPI; si no, use `@cumplida/cfdi-lector`
en npm y cámbielo en el README.

## npm

```sh
cd js
npm login                      # una sola vez, con la cuenta de Cumplida
npm publish --dry-run          # revise la lista de archivos: src/, bin/, README.md, LICENSE, package.json
npm publish --access public
```

Se comprueba con `npx cfdi-lector --ayuda`.

## PyPI

```sh
cd python
python3 -m pip install --upgrade build twine
python3 -m build               # crea dist/cfdi_lector-0.1.0.tar.gz y el .whl
python3 -m twine check dist/*
python3 -m twine upload dist/*  # pide el token de PyPI (usuario: __token__)
```

Se comprueba en un entorno limpio:

```sh
python3 -m venv /tmp/prueba && /tmp/prueba/bin/pip install cfdi-lector && /tmp/prueba/bin/cfdi-lector --ayuda
```

## Etiqueta en GitHub

La herramienta [xml-a-excel](https://github.com/Cumplida/xml-a-excel) copia la biblioteca desde una etiqueta fija
(`v0.1.0`), así que cada versión lleva la suya:

```sh
git tag -a v0.1.0 -m "v0.1.0"
git push origin v0.1.0
```

Y una *release* en GitHub con el texto de `CHANGELOG.md` de esa versión.
