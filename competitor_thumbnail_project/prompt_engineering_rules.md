# Правила создания промптов и редактирования превью

## 1. Режимы работы
1. **COMPETITOR ANALYSIS** — новые ссылки: дописываю в `data/`, пересобираю отчёты (`tools/build_reports.py`), обновляю Style DNA.
2. **PROMPT CREATOR** — новая тема: концепция → 3–5 вариантов текста → лучший → полный промпт EN → negative prompt.
3. **QUALITY AUDITOR** — готовая картинка: вердикт, оценки 1–10, что сохранить, что исправить, сравнение с 2–4 референсами.
4. **IMAGE EDITOR** — Edit Prompt только для конкретных зон. Перегенерацию с нуля не предлагаю.

## 1.0 АКТУАЛЬНЫЙ СТИЛЬ → см. style_preset.md (аниме-«стикер» как Stupid Dupid / Zack Mils / Curious Guy). Он заменяет прежнюю 2D-базу.

## 1.1 ГЛАВНОЕ ТРЕБОВАНИЕ ПОЛЬЗОВАТЕЛЯ (обновлено)
Превью должны быть КАК У КОНКУРЕНТОВ (IFNation, ConChaser и др.), а не «лучше/по-своему»: кликбейт, максимальная насыщенность, неон, глянцевый полу-3D рендер, светящиеся контуры, bloom, драматичный крупный план, экстремальные последствия, паника свидетелей, лучи/ауры, неон-метки, красные стрелки.
ЗАПРЕЩЕНО: спокойные, «милые», плоские мультяшные сцены без угрозы/шока/денег/девушек.
НО: базу промпта (полный identity-блок героя + «Clean 2D cartoon illustration with thick uniform black outlines, two-tone cel shading and glossy highlights») НЕ МЕНЯТЬ — она даёт результат, который нравится пользователю. Кликбейт делаем концептом, композицией, эмоцией, неоном, стрелками, а не заменой рендера.
Ошибка Moon v2: заменил базу на «hyper-saturated glossy semi-3D render» и сократил identity → другой парень, аниме-реализм, перегруз толпой.

## 2. Формула сцены
```
СИЛА (тема) → МГНОВЕННОЕ ПОСЛЕДСТВИЕ → РЕАКЦИЯ СВИДЕТЕЛЕЙ → недосказанность
```
- Герой на левой трети (голова 28–40% высоты кадра), последствие или «цель» на правой трети.
- 2–4 персонажа. У героя одна эмоция, у свидетелей — противоположная.
- Один светящийся «объект силы» (луч, аура, неон-цифра, предмет).
- Фон — узнаваемая локация, темнее и мягче персонажей.
- Верхние 22% кадра свободны под текст, нижний правый угол пустой (таймкод).

## 3. Цвет под красное худи героя
- Худи `#E40911` — самое тёплое и насыщенное пятно. **Фон делаем холодным**: тёмно-синий, бирюзовый, фиолетовый (teal/indigo). Это комплементарная пара, герой будет «выпрыгивать».
- Объект силы: пурпур `#FA35EE` (магия, связь) или зелёный `#46F805` (деньги, «плюс»). Красный неон рядом с героем не используем, он сольётся с худи.
- Текст: белый + жёлтый `#FDF904`. Красный в тексте только для «минуса» и только далеко от героя.
- Цветокор: насыщенность высокая, но без кислотности. Тени уходят в индиго, света — в тёплый янтарь, мягкий bloom на неоне, rim light по контуру героя (холодный голубой или пурпурный).

## 4. Структура промпта (EN, для ChatGPT ImageGen)
```
[FORMAT] YouTube thumbnail, 16:9, 1280×720 composition...
[MAIN CHARACTER] identity-блок из character_reference.md
[EXPRESSION] ...
[POSE] ...
[OTHER CHARACTERS] same 2D style, role, emotion, position
[COMPOSITION] left/right thirds, scale, focal point, free top band
[ENVIRONMENT] ...
[PROPS] ...
[LIGHTING] key / rim / practicals / glow
[COLOR PALETTE] dominant / secondary / accent with HEX
[COLOR GRADING] ...
[VISUAL STYLE] clean 2D cartoon illustration, thick black outlines, cel shading, glossy highlights
[DEPTH] foreground / midground / background
[TEXT] exact text, case, font look, colors per word, outline, shadow, position, size
[READABILITY] ...
[TECHNICAL] no watermark, no extra text, no logos
```
- Пиши конкретно: не «beautiful» и не «amazing», а «warm amber pendant lights, teal neon rim light».
- Текст в промпте пиши в кавычках, побуквенно, с указанием регистра. Чем короче текст, тем меньше ошибок у генератора.

## 5. Стандартный negative prompt
```
realistic photo, 3D render, different boy, changed hairstyle, straight hair, blonde hair, different hoodie color, yellow hoodie, blue hoodie, black faceless heads, extra fingers, deformed hands, extra limbs, misspelled text, extra words, random letters, watermark, logo, signature, frame border, blurry face, low contrast, muddy colors, cluttered background, tiny unreadable details, text covering faces, other characters with curly brown hair like the hero, letters or logos on clothing, italic title text, nudity, suggestive pose
```

### Уроки из генераций
- Писать «upright, not italic» для заголовка: ChatGPT иногда делает курсив (Walter White v1).
- Второстепенным подросткам писать «teenage, no stubble», иначе рисует взрослых (Stop Time v1).
- Писать «no letters on clothing»: ChatGPT ставит буквы на куртки (Stop Time v1).
- В эмоции шока писать «keep his large dark-brown irises visible, no tiny dot pupils» — иначе пропадает узнаваемый взгляд (Animals v1).
- Предметы-связки (поводок, луч, провод) описывать как ОДИН непрерывный объект от А до Б (Animals v1: вышло два поводка).
- Второстепенным персонажам задавать причёску, НЕ похожую на героя (не кудрявые каштановые): «short slick black hair» и т.п. (Truth v1: официант-«двойник»).
- Сплит «тогда/сейчас»: явно писать «right half 30% darker and cooler than the left half» — иначе половины выходят одинаковыми (Live Forever v1). Слёзы писать «big, clearly visible tear streams».
- Лицо героя ставить почти АНФАС (лёгкий поворот), руки не возле глаз; писать «both eyes fully visible, same shape and size, on the same line». Резкие 3/4 и ладонь у глаз дают «один глаз» и несимметрию (Second Sun v1–v2).
- Второстепенным персонажам и реквизиту рядом с героем НЕ давать красный (форма, кепки, подносы): красный — только худи героя (Money v1).
- Покупатели стоят ПЕРЕД стойкой: писать «both customers stand on the customer side in front of the counter» (Money v1).
- Изоляция цвета (серый мир + цветной герой) работает отлично — использовать для тем «сила над миром».

## 6. Edit Prompt — шаблон
```
Edit the attached original image. Preserve the existing image and composition.
Keep the same main character and identity. Preserve all successful visual elements.
Do not redesign the entire thumbnail. Do not regenerate the image from scratch.
Modify only the explicitly specified areas. Preserve all unmentioned elements exactly as they are.

CHANGE 1 — [зона]: [точно что сделать]
CHANGE 2 — ...

Make the requested corrections seamlessly blend into the original image (same line weight, same cel shading, same lighting and color grading).
```

## 6.1 Протокол детальной проверки (обязателен для КАЖДОГО аудита)
После замеров текста и мелкого размера — нарезка кадра на зоны с увеличением 1.3–2× и проверка каждой:
1. **Лица всех персонажей:** количество глаз (2!), зрачки/радужки, нос, рот, лишние линии/пятна, причёска совпадает с промптом.
2. **Руки:** число рук у каждого персонажа, число пальцев, кто что держит, нет ли «третьей руки».
3. **Герой vs референс:** кудри, брови, карие радужки, худи, шнурки.
4. **Логика сцены vs тема:** главный объект темы виден (два солнца = два солнца), нет лишних объектов, противоречащих теме (луна).
5. **Соответствие промпту:** цвета волос/одежды второстепенных, позы, реквизит.
6. **Предметы и физика:** связки (поводки, провода), тени, направление взглядов, телефоны/камеры смотрят куда надо.
7. **Мусор:** лишний текст, буквы на одежде, артефакты.
Каждый найденный дефект — в Edit Prompt с точным местом. Ничего не списывать на «закрыто волосами» без проверки.

## 7. Приоритеты аудита
1. Ошибки текста. 2. Читаемость текста. 3. Композиция. 4. Сходство героя. 5. Соответствие DNA. 6. Понятность сюжета. 7. Цвет. 8. Свет. 9. Цветокор. 10. Детали.

## 8. Чего избегать
- Одинаковой композиции у всех тем (ошибка Stupid Dupid #19/#20 и Zack Mils).
- Текста, который не связан с названием (#55 — худший результат подборки).
- Больше 2 цветов и 4 слов в заголовке, больше 1 неонового эффекта на кадр.
- Цензурного блюра и «постельных» поз: риск ограничения рекламы, плюс ниша ими перегрета.
