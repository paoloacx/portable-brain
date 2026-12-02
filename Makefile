# Tareas del proyecto. Todo se ejecuta en local; nada despliega por su cuenta.
PY := python3
WEB := cd web &&

.PHONY: help test test-core test-gui test-web build schemas lint verify deploy-check

help:
	@grep -E '^[a-z-]+:.*##' $(MAKEFILE_LIST) | sed 's/:.*##/\t/'

test: test-core schemas test-web ## Todas las pruebas y las guardas

test-core: ## Pruebas del núcleo Python (biblioteca estándar)
	$(PY) -m unittest discover -p 'test_*.py'

test-gui: ## Humo de la interfaz Qt (requiere PySide6; usa la plataforma offscreen)
	QT_QPA_PLATFORM=offscreen $(PY) -m unittest test_desktop_app -v

schemas: ## El esquema publicado no pierde restricciones del raíz
	$(PY) web/check-schemas.py

build: ## Reconstruye web/site desde web/sources y web/overlays
	$(WEB) $(PY) restore-artifacts.py

test-web: build ## Pruebas de navegador y protocolo (requiere npm ci y Chromium)
	$(WEB) npm test

lint: ## ruff sobre el Python (opcional: pip install ruff)
	$(PY) -m ruff check . || echo 'ruff no instalado: pip install ruff'

verify: schemas build ## La reconstrucción no debe cambiar lo versionado
	@test -z "$$(git status --porcelain)" && echo 'reconstruir no cambia nada versionado'

deploy-check: ## Lo publicado coincide con web/site (necesita red)
	./scripts/check-deploy.sh $(URL)
