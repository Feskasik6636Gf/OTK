# Competitor Thumbnail Project — ниша «What If…»

**Цель:** изучить визуальную ДНК превью конкурентов и делать по ней сильные превью для своего канала с собственным героем (кудрявый парень в красном худи).

## Статус (29.11.2026)
| Показатель | Значение |
|---|---|
| Получено ссылок | 60 |
| Обработано | 60 |
| Превью просмотрено визуально | 60 (все в maxres 1280×720) |
| Недоступно | 0 |
| Просмотры получены | 58 из 60 (#25, #28 — н/д) |
| Каналов в выборке | 21 |
| Style DNA | ✅ готов |
| Идеи + промпты | ✅ 5 шт. |

## Файлы
| Файл | Что внутри |
|---|---|
| `video_list.md` | все 60 ссылок, названия, каналы, просмотры, статус |
| `thumbnail_analysis.md` | детальный разбор каждого превью + измеренные цвета |
| `style_dna.md` | общая ДНК стиля, кластеры, ALWAYS / FREQUENT / OCCASIONAL / EXCEPTIONS |
| `text_style_analysis.md` | тексты, шрифты, цвета (HEX), обводки, расположение |
| `competitor_comparison.md` | топ-5, слабые места конкурентов, чек-лист из 10 пунктов |
| `character_reference.md` | описание героя + identity-блок для промптов |
| `prompt_engineering_rules.md` | правила промптов, negative prompt, шаблон Edit Prompt |
| `thumbnail_ideas.md` | 5 идей с готовыми промптами |
| `character/hero_reference.png` | лист персонажа (прикладывать к каждой генерации) |
| `reference_thumbnails/` | 60 превью (640×360) + сетки `grids/` |
| `data/` | сырые данные: meta, views, measure (цвета), analysis.json |
| `tools/build_reports.py` | пересборка `video_list.md` и `thumbnail_analysis.md` из `data/` |

## Как продолжать работу
1. **Новая тема** → режим PROMPT CREATOR: прочитать `style_dna.md`, `character_reference.md`, `prompt_engineering_rules.md`. Выдать концепцию, 3–5 вариантов текста и промпт.
2. **Готовая картинка** → режим AUDITOR: оценить по чек-листу из `competitor_comparison.md`, сравнить с 2–4 похожими референсами, дать Edit Prompt только для проблемных зон.
3. **Новые ссылки конкурентов** → дописать в `data/` (meta.tsv, views.tsv, measure.json, analysis.json), запустить `python3 -I competitor_thumbnail_project/tools/build_reports.py`, обновить Style DNA. Уже обработанные ссылки повторно не анализировать.

## Что осталось
- Получить от тебя темы роликов и сделать по ним промпты.
- Проверять готовые генерации (аудит + Edit Prompt).
