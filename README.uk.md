# NORTHBOUND Developer Toolkit

NORTHBOUND — відкритий MIT-інструмент для read-only аудиту проєктів, inventory активів, пошуку дублікатів, texture budget, аналізу геометрії/матеріалів/освітлення, безпечних backup/restore, BEFORE/AFTER порівняння та автономних HTML dashboard.

> **Release candidate:** Версія 1.0.0rc7 не є стабільним релізом. Реальне тестування Unreal Engine та Blender ще не проведено.

## Встановлення

```sh
git clone https://github.com/dimademchuk7619-netizen/NORTHBOUND-Developer-Toolkit.git
cd NORTHBOUND-Developer-Toolkit
python -m pip install .
nbtk --version
```

## Приклади

```sh
nbtk health /path/to/Project
nbtk inventory /path/to/Project
nbtk duplicates /path/to/Project
nbtk textures /path/to/Project --budget-mb 512 --max-size 4096
nbtk backup /path/to/Project /path/to/backups/project-1
nbtk verify /path/to/backups/project-1
nbtk restore /path/to/backups/project-1 /path/to/restored
nbtk dashboard health.json -o health.html
nbtk export health.json --format csv -o health.csv
nbtk advanced /path/to/Project --profile HIGH --workers 4 --memory-limit-mb 256
nbtk geometry editor-report.json --polygon-budget 2500000
nbtk materials editor-report.json
nbtk lighting editor-report.json
nbtk diff before.json after.json
nbtk benchmark /path/to/Project --repeats 3
```

Підтримувані Python: 3.10, 3.11, 3.12. CI: Linux і Windows. Runtime-залежностей без оплати немає.

## Stage 10.3 production validation

RC7 перевірено локально: повний Python regression — 473 тести, 0 failures/errors,
3 skipped; IDE GUI smoke під Xvfb пройшов; 8 AI-провайдерів перевірено через mock API;
20 агентських ролей координуються в одному bounded plan; SQLite Memory, Git,
індексація та security boundaries мають targeted tests. 10k-file index проіндексував
10000 файлів за 0.422s, process max RSS 33356 KB.

Mock API не підтверджує реальні credentials/live connections. Реальне тестування
Unreal Engine/Blender не проведено. Справжній Xvfb screenshot:
`docs/screenshots/stage10.3-ide-xvfb.png`.

## Обмеження

- Бінарні `.uasset`/`.umap` не парсяться.
- Для детального геометричного, матеріального та lighting аналізу потрібні editor reports.
- Реальне тестування Unreal Engine та Blender не проведено.
- Health score і texture estimate є евристиками, а не вимірюваннями продуктивності.

Повна англійська документація: [README.md](README.md).
