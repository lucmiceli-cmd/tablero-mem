name: Actualizar tablero

on:
  workflow_dispatch:          # permite correrlo a mano desde la pestaña Actions
  schedule:
    - cron: "17 3,11,15,21 * * *"   # 4 veces por día (hora UTC)

permissions:
  contents: write

jobs:
  actualizar:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    concurrency:
      group: tablero
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - run: pip install -r requirements.txt

      - run: python -u actualizar.py

      - name: Guardar datos y gráficos
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add datos graficos
          if git diff --cached --quiet; then
            echo "Sin cambios"
          else
            git commit -m "Actualización automática $(date -u +'%Y-%m-%d %H:%M') UTC"
            git push
          fi
