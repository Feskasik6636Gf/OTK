# Главный герой — CHARACTER REFERENCE

Файл-референс: `character/hero_reference.png` (лист персонажа: лицо анфас ¾, профиль, полный рост).
**При каждой генерации в ChatGPT ImageGen прикрепляй это изображение.** Без него генератор нарисует другого мальчика.

## Внешность (цвета измерены по референсу)
| Элемент | Описание | HEX |
|---|---|---|
| Возраст (визуально) | подросток ~15–16 лет, мягкие детские черты | — |
| Стиль рисовки | 2D-мультфильм, толстый ровный чёрный контур, cel-shading в 2 тона, без текстур | — |
| Волосы | пышные, растрёпанные, волнисто-кудрявые; длинная чёлка падает на лоб и глаза, пряди торчат вверх («антенны»), закрывают уши; вихры на затылке | средний `#934025`, тень `#632816` |
| Брови | толстые, тёмно-коричневые, почти прямые, немного «сердитые» к переносице | `#632816` |
| Глаза | крупные, тёмно-карие радужки, большой чёрный зрачок, белый блик; тяжёлая верхняя линия века; по умолчанию полуприкрытые, расслабленные | карий ≈`#6B3A22` |
| Лицо | округлое, мягкий подбородок, нос — простая линия-крючок, лёгкий румянец на щеках | кожа `#FDBE8F` |
| Улыбка по умолчанию | закрытая самоуверенная полуулыбка | — |
| Худи | ярко-красное, капюшон, белые шнурки с металлическими наконечниками, карман-кенгуру | `#E40911` |
| Штаны | широкие, чёрно-графитовые | `#362B29` |
| Кеды | красные с белой подошвой, белым носком и белыми шнурками | — |
| Поза по умолчанию | руки в кармане худи, расслабленная стойка | — |

## Что НЕЛЬЗЯ менять
- Причёску (объём, кудри, чёлку на глазах), цвет волос и цвет кожи.
- Форму глаз и толстые брови, то есть «лицо» героя.
- **Красное худи с белыми шнурками** — это фирменный цвет, ни у одного из 21 конкурента его нет.
- Стиль рисовки: 2D с толстым контуром, не 3D и не реализм.

## Что МОЖНО менять под сцену
- Эмоцию (шок, самодовольство, страх, смущение, смех) и позу.
- Свет и цветокор: ночной неон, rim light, отражения света на худи.
- Аксессуары поверх образа (корона, кепка, рюкзак, наушники), если этого требует сюжет и они не закрывают волосы и лицо.
- Возраст — только если это сюжет (младенец, дедушка). Тогда сохраняй кудри, брови и красное худи.

## Identity-блок для промптов (вставлять как есть)
```
MAIN CHARACTER (use the attached character sheet as the strict identity reference): a teenage boy (about 15) drawn in clean 2D cartoon style with thick uniform black outlines and two-tone cel shading. Big messy voluminous wavy-curly chestnut-brown hair (#934025 with #632816 shadows), long fringe falling over the forehead and partly over the eyes, a few strands sticking up on top, hair covering the ears. Thick dark-brown straight eyebrows. Large dark-brown eyes with big black pupils and a white highlight, heavy upper eyelid line. Round soft face, warm peach skin (#FDBE8F), simple small nose, light cheek blush. Bright red hoodie (#E40911) with hood, white drawstrings with metal tips, kangaroo pocket; baggy charcoal-black pants; red sneakers with white soles and white toe caps. Keep this exact face, hairstyle, colors and outfit — do not redesign him, do not make him realistic or 3D.
```
