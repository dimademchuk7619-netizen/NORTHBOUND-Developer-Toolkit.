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

## Stage 10.3 production validation (RC7 baseline)

RC7 перевірено локально: повний Python regression — 473 тести, 0 failures/errors,
3 skipped; IDE GUI smoke під Xvfb пройшов; 8 AI-провайдерів перевірено через mock API;
20 агентських ролей координуються в одному bounded plan; SQLite Memory, Git,
індексація та security boundaries мають targeted tests. 10k-file index проіндексував
10000 файлів за 0.422s, process max RSS 33356 KB.

Mock API не підтверджує реальні credentials/live connections. Реальне тестування
Unreal Engine/Blender не проведено. Справжній Xvfb screenshot:
`docs/screenshots/stage10.3-ide-xvfb.png`.

## Stage 11 development validation

Поточна branch `feature/stage11-production-validation` додає:

- Порівняння офіційних endpoints для OpenAI, Anthropic, Gemini, DeepSeek,
  Qwen, OpenRouter, Ollama та OpenAI-compatible.
- Чіткий поділ mock/real API tests. Реальні платні API tests потребують
  окремого дозволу та credentials і не запускались.
- Контрольовану передачу завдань між 20 агентськими ролями з model
  assignments, request/time/iteration limits та explicit confirmation.
- Atomic local session checkpoints для повного unsaved editor text, dirty
  state, open tabs/current tab; restart restore через global last-project.
- Security/dependency audit, path/symlink checks, external transfer
  confirmation та shell hardening integrated terminal.
- Batched SQLite incremental indexing для великих проєктів.

Поточні обмеження середовища:

- Немає real paid API credentials/permission.
- Немає Unreal Editor/Blender executable.
- i5-13420H / Intel UHD / 16 GB RAM недоступний; profile не перевірено.
- Поточний GUI smoke без Tk display пропущено; історичний Xvfb smoke RC7
  залишає окремий результат.
- Користувачів, завантажень, stars/reviews не вигадано.

## Обмеження

- Бінарні `.uasset`/`.umap` не парсяться.
- Для детального геометричного, матеріального та lighting аналізу потрібні editor reports.
- Реальне тестування Unreal Engine та Blender не проведено.
- Health score і texture estimate є евристиками, а не вимірюваннями продуктивності.
- Прямі library calls `chat()`/`AIStudio.send()` не примушують UI confirmation.
  Вбудовані застосунки мають реалізувати confirmation на власній boundary.
- Prompt-injection markers є попередженнями, не повним захистом.
- Integrated-terminal denylist не є повною unsafe-command boundary.

Повна англійська документація: [README.md](README.md).
