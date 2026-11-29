"""Собирает HTML-отчёт (страница-артефакт) из data/ и thumbnail_ideas.md.

    python3 -I competitor_thumbnail_project/tools/build_report_html.py <out_dir>

В <out_dir> появятся index.html, img/NN.jpg и img/hero.jpg.
"""
import html
import json
import os
import re
import statistics
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_reports import CLUSTERS, load, subs_int, to_int  # noqa: E402

OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
E = html.escape

meta = load()
for n, v in meta.items():
    src = os.path.join(ROOT, 'reference_thumbnails', f"{n}_{v['id']}.jpg")
    Image.open(src).convert('RGB').resize((480, 270), Image.LANCZOS).save(os.path.join(OUT, 'img', f'{n}.jpg'), quality=78)
hero = Image.open(os.path.join(ROOT, 'character', 'hero_reference.png')).convert('RGB')
hero.thumbnail((900, 600))
hero.save(os.path.join(OUT, 'img', 'hero.jpg'), quality=82)

# ---------- ideas
ideas_md = open(os.path.join(ROOT, 'thumbnail_ideas.md'), encoding='utf-8').read()
neg = re.search(r'```\n(realistic photo.*?)\n```', ideas_md, re.S).group(1)
ideas = []
for block in re.split(r'\n## ', ideas_md)[1:]:
    head = block.split('\n', 1)[0]
    bullets = re.findall(r'^- \*\*(.+?):\*\* (.+)$', block, re.M)
    prompt = re.search(r'```\n(.*?)\n```', block, re.S).group(1)
    ideas.append(dict(head=head, bullets=bullets, prompt=prompt))


def md_inline(s):
    s = E(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    s = re.sub(r'`(#[0-9A-Fa-f]{6})`', r'<span class="hex"><i style="background:\1"></i>\1</span>', s)
    return s


# ---------- stats
by = {}
for v in meta.values():
    by.setdefault(v['a']['cl'], []).append(v)
cl_rows = []
for k in ['C', 'A', 'B2', 'B']:
    views = [to_int(x['views']) for x in by[k] if x['views']]
    cl_rows.append((k, len(by[k]), statistics.median(views)))
vmax = max(r[2] for r in cl_rows)


def ratio(v):
    vi, si = to_int(v['views']), subs_int(v['subs'])
    return vi / si if vi and si else None


def fmt_views(s):
    if not s:
        return 'н/д'
    x = to_int(s)
    return f'{x / 1e6:.2f} млн' if x >= 1e6 else f'{x / 1e3:.0f} тыс.'


TOP = [('34', 'Причина и следствие в одном сплите: он смеётся — она краснеет. 3 слова, синий мир против розового.'),
       ('32', 'Ирония цифр: у бездомного $8.7 млрд в будущем. Точная длинная сумма = правдоподобие и вопрос «как?».'),
       ('50', 'Ложь и её результат в одном кадре: пузырь со штампом LIE, а рядом уже появилась девушка.'),
       ('52', 'Свежий мир: последний ребёнок на Земле — экспонат музея. Скука героя против толпы с лупой.'),
       ('07', 'Три противоположные реакции на одну мысль: нож у отца, польщённая мама, шок девушки.')]

WEAK = [
    ('Безликие герои', '19 из 60 превью — чёрные глянцевые головы, каналы не отличить. У твоего героя настоящее лицо и <strong>красное худи, которого нет ни у кого</strong>.'),
    ('Шаблонность', 'Stupid Dupid #19 и #20 — почти одна картинка; у Zack Mils 8 из 10 превью одинаковые (медиана 340 тыс. при 45 тыс. подписчиков). Каждой теме — своя композиция.'),
    ('Нет текста там, где нужен', '19 превью без заголовка: медиана ≈277 тыс. против ≈384 тыс. с текстом. #36 «90 дней» не показывает результат.'),
    ('Текст не про видео', '#55 «100% OBEY» при теме про агента — худший результат подборки (0.4× к подписчикам).'),
    ('Перегруз', '#48: пять текстовых элементов спорят; #31: четыре неон-метки. Один объект силы, одна строка текста.'),
    ('Мелочь не читается', 'Пузырь «il est mignon…» (#45), ярлык «5 YRS AGO» (#56), табличка (#52) теряются на телефоне.'),
    ('Перегретая тема crush', '21 из 60 названий про crush, много «постельных» поз. Темы суперсил без романтики (#01, #04, #06, #07) дают 1M+.'),
    ('Всё ночью', 'Кластер A почти целиком ночной — превью сливаются в ленте. Солнечная сцена с красным худи на голубом небе выделится.'),
]

CHECK = [
    'Читается за 1 секунду в размере 160×90',
    'Лицо героя крупно (голова 28–40% высоты), эмоция на максимум',
    'Красное худи и кудри на месте — герой узнаваем без подписи',
    'Видно силу и её последствие, финал не показан',
    'У второго персонажа противоположная эмоция',
    'Текст 1–4 слова, белый + одно жёлтое слово, чёрная обводка, сверху',
    'Один светящийся объект силы, не больше',
    'Холодный фон (индиго, бирюза) против красного худи, rim light',
    'Максимум 4 персонажа, нет мелкого текста, правый нижний угол пуст',
    'Композиция не повторяет прошлое превью',
]

DNA = [
    ('Формула сцены', 'Сила → мгновенное последствие → реакция свидетелей. Финал не показан.'),
    ('Композиция', 'Герой на левой трети (голова 25–45% кадра), последствие справа, текст сверху. 2–4 персонажа.'),
    ('Эмоции', 'Гипер-эмоция крупно: шок, самодовольство, смущение. Капля пота (~34 превью), румянец, «!!»-штрихи.'),
    ('Палитра', 'Тёмная холодная база (индиго, фиолет) + тёплые практические огни + один неон: пурпур, зелёный или красный.'),
    ('Свет и цветокор', 'Ночные интерьеры, rim light по контуру, bloom на неоне. Тени в индиго, света в янтарь. Насыщенность 0.55–0.7.'),
    ('Текст', '1–4 слова (в среднем 2.8), белый + жёлтое ключевое слово в конце, heavy geometric sans, толстая чёрная обводка, верх.'),
    ('Фирменный цвет героя', 'Худи = бренд: жёлтое (IFNation, ConChaser), синее (Zack Mils), зелёное (Stupid Dupid). Красного нет ни у кого.'),
    ('Не копировать', 'Безликие головы, шаблон «девушка ползёт по кровати», цензурный блюр, чужие сюжеты один в один.'),
]

TEXT_ROWS = [
    ('Реплика в кавычках', '“welcome, sir.” · “he won’t wake up” · “i’m single.”'),
    ('Оправдание с многоточием', 'i just said hi.. · your mom’s hot.. · sorry..'),
    ('Цифра-итог', '$1,000,000 TIP · +∞ IQ · +$1'),
    ('Ярлык + стрелка', 'A BILLIONAIRE → · MY EX. → · YOU →'),
    ('Шкала', 'DAY 1 / DAY 30 · YOU / YOUR CRUSH'),
]
TEXT_COLORS = [('#FFFFFF', 'Белый — основа'), ('#FDF904', 'Жёлтый — ключевое слово, 16 из 26'),
               ('#FB0A73', 'Розовый — романтика и «жуть»'), ('#FA0A35', 'Красный — минус, опасность'),
               ('#46F805', 'Зелёный — деньги, плюс'), ('#FA35EE', 'Пурпур — луч силы')]

# ---------- render
P = []
w = P.append
w('''<title>ДНК превью What If</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Unbounded:wght@600;800&family=Onest:wght@400;500;700&family=JetBrains+Mono:wght@500&display=swap">
<style>
/* Layout: одна колонка-«монтажный стол»: сводка → ДНК → топ → слабые места → чек-лист → идеи → все 60 карточек сеткой */
:root{
  --bg:#F5F4FA; --panel:#FFFFFF; --fg:#17142E; --muted:#5D5A78; --line:#E1DEEE;
  --ink:#2A1F8F; --mark:#FDF904; --markfg:#17142E; --hero:#E40911;
  --cA:#B21FB0; --cB:#D6246E; --cB2:#2F8A1F; --cC:#B86A00; --cD:#6A6780;
  --display:"Unbounded","Arial Black",system-ui,sans-serif;
  --body:"Onest",system-ui,-apple-system,"Segoe UI",sans-serif;
  --mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#0E0C1E; --panel:#17152C; --fg:#ECEAF6; --muted:#A6A2C4; --line:#2C2948;
  --ink:#B9B0FF; --mark:#FDF904; --markfg:#17142E; --hero:#FF3B40;
  --cA:#F05CEE; --cB:#FF5C9A; --cB2:#6EDB55; --cC:#FFB547; --cD:#A6A2C4; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#0E0C1E; --panel:#17152C; --fg:#ECEAF6; --muted:#A6A2C4; --line:#2C2948;
  --ink:#B9B0FF; --mark:#FDF904; --markfg:#17142E; --hero:#FF3B40;
  --cA:#F05CEE; --cB:#FF5C9A; --cB2:#6EDB55; --cC:#FFB547; --cD:#A6A2C4; color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--body);font-size:16px;line-height:1.55}
.wrap{max-width:1180px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:28px 64px;display:grid;grid-template-columns:minmax(0,1fr);gap:56px}
h1,h2,h3{font-family:var(--display);line-height:1.15;text-wrap:balance;margin:0}
h1{font-size:clamp(28px,5vw,48px);font-weight:800;letter-spacing:-.01em}
h2{font-size:clamp(20px,3vw,28px);font-weight:800}
h3{font-size:16px;font-weight:600}
p{margin:0}
.mark{background:var(--mark);color:var(--markfg);padding:0 .18em;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.lede{color:var(--muted);max-width:68ch;margin-top:12px}
.eyebrow{font-family:var(--mono);font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
section{display:grid;gap:20px;min-width:0}
.facts{display:flex;flex-wrap:wrap;gap:10px 28px;margin-top:20px}
.facts div{display:grid}
.facts b{font-family:var(--display);font-size:26px;font-variant-numeric:tabular-nums}
.facts span{color:var(--muted);font-size:14px}
.bars{display:grid;gap:10px;max-width:760px}
.bar{display:grid;grid-template-columns:minmax(0,15rem) 1fr;gap:12px;align-items:center}
.bar .lab{font-size:14px;min-width:0}
.bar .track{background:var(--line);height:26px;position:relative;border-radius:3px}
.bar .fill{height:100%;border-radius:3px}
.bar .val{position:absolute;left:8px;top:50%;transform:translateY(-50%);font-family:var(--mono);font-size:12px;color:var(--fg)}
.note{font-size:14px;color:var(--muted);max-width:70ch}
.dna{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:1px;background:var(--line);border:1px solid var(--line)}
.dna div{background:var(--panel);padding:16px;display:grid;gap:6px;align-content:start}
.dna p{font-size:15px}
.twocol{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:24px}
table{border-collapse:collapse;width:100%;font-size:15px}
td{border-top:1px solid var(--line);padding:8px 10px 8px 0;vertical-align:top}
td:first-child{color:var(--muted);width:42%}
.sw{display:grid;gap:8px}
.sw div{display:flex;gap:10px;align-items:center;font-size:15px}
.sw i,.hex i{display:inline-block;width:18px;height:18px;border-radius:3px;border:1px solid var(--line);flex:none}
.hex{font-family:var(--mono);font-size:12px;display:inline-flex;gap:5px;align-items:center;white-space:nowrap}
.hex i{width:12px;height:12px}
.top{display:grid;gap:16px}
.toprow{display:grid;grid-template-columns:minmax(0,320px) minmax(0,1fr);gap:20px;align-items:center;background:var(--panel);border:1px solid var(--line);padding:14px}
.toprow img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;border-radius:4px}
.toprow .rank{font-family:var(--display);font-size:34px;color:var(--ink);line-height:1}
.toprow .meta{font-family:var(--mono);font-size:13px;color:var(--muted)}
.toprow > div{display:grid;gap:8px;min-width:0}
.weak{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:18px 28px}
.weak div{display:grid;gap:4px;border-top:3px solid var(--hero);padding-top:10px}
.weak p{font-size:15px}
.check{list-style:none;padding:0;margin:0;display:grid;gap:8px;counter-reset:c}
.check label{display:flex;gap:12px;align-items:flex-start;cursor:pointer;font-size:16px}
.check input{width:20px;height:20px;margin-top:2px;accent-color:var(--hero);flex:none}
.heroref{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:20px;align-items:center}
.heroref img{width:100%;border-radius:4px;border:1px solid var(--line);background:#DEDDDD}
.idea{background:var(--panel);border:1px solid var(--line);padding:18px;display:grid;gap:12px;min-width:0}
.idea ul{margin:0;padding-left:18px;display:grid;gap:4px;font-size:15px}
.idea h3{font-size:17px}
.prompt{position:relative;min-width:0}
.prompt pre{margin:0;background:var(--bg);border:1px solid var(--line);padding:14px;font-family:var(--mono);font-size:12.5px;line-height:1.5;white-space:pre-wrap;word-break:break-word;max-height:220px;overflow:auto}
.prompt pre.open{max-height:none}
.btns{display:flex;gap:8px;flex-wrap:wrap}
button{font-family:var(--body);font-size:14px;font-weight:700;border:1.5px solid var(--fg);background:var(--fg);color:var(--bg);padding:7px 14px;border-radius:999px;cursor:pointer}
button.ghost{background:transparent;color:var(--fg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
.filters{display:flex;flex-wrap:wrap;gap:8px}
.filters button{background:transparent;color:var(--fg);font-weight:500}
.filters button[aria-pressed="true"]{background:var(--fg);color:var(--bg)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:18px}
.card{background:var(--panel);border:1px solid var(--line);display:grid;grid-template-rows:auto 1fr;min-width:0}
.card img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}
.card .bd{padding:12px 14px 14px;display:grid;gap:7px;align-content:start;min-width:0}
.card .t{font-weight:700;font-size:15px;line-height:1.35}
.card .m{font-family:var(--mono);font-size:12px;color:var(--muted);display:flex;flex-wrap:wrap;gap:4px 10px}
.card .q{font-size:14px}
.card .q b{color:var(--muted);font-weight:500}
.chip{font-family:var(--mono);font-size:11px;padding:1px 7px;border-radius:999px;border:1.5px solid currentColor;font-weight:500}
.cA{color:var(--cA)} .cB{color:var(--cB)} .cB2{color:var(--cB2)} .cC{color:var(--cC)} .cD{color:var(--cD)}
.pal{display:flex;gap:3px}
.pal i{flex:1;height:8px;border-radius:2px}
a{color:var(--ink)}
code{font-family:var(--mono);font-size:.88em;overflow-wrap:anywhere}
.foot{font-size:14px;color:var(--muted)}
@media (max-width:640px){.toprow,.heroref{grid-template-columns:1fr}.bar{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
<div class="wrap">
<header>
  <p class="eyebrow">Ниша «What If…» · 2D-анимация · 29.11.2026</p>
  <h1>ДНК превью <span class="mark">What If</span></h1>
  <p class="lede">Разбор 60 превью конкурентов: что на них, почему кликают, какие закономерности повторяются. В конце — 5 идей для твоего канала с готовыми промптами для ChatGPT.</p>
  <div class="facts">
    <div><b>60/60</b><span>превью просмотрено</span></div>
    <div><b>21</b><span>канал</span></div>
    <div><b>58</b><span>роликов с просмотрами</span></div>
    <div><b>2.8</b><span>слова в среднем заголовке</span></div>
  </div>
</header>
''')

w('<section><h2>Что набирает больше</h2><p class="note">Медиана просмотров по стилю. Превью с «механикой силы» (луч, аура, неон-цифры) и коротким текстом набирают в 2–2.5 раза больше, чем аниме-романтика без текста. На просмотры влияют ещё тема, название и размер канала.</p><div class="bars">')
for k, n_, med in cl_rows:
    pct = med / vmax * 100
    w(f'<div class="bar"><div class="lab"><span class="chip c{k}">{k}</span> {E(CLUSTERS[k])} · {n_} шт.</div>'
      f'<div class="track"><div class="fill" style="width:{pct:.0f}%;background:var(--c{k});opacity:.35"></div><span class="val">{med/1000:.0f} тыс.</span></div></div>')
w('</div></section>')

w('<section><h2>Style DNA коротко</h2><div class="dna">')
for h, t in DNA:
    w(f'<div><h3>{E(h)}</h3><p>{E(t)}</p></div>')
w('</div><div class="twocol"><div><p class="eyebrow">Типы текста</p><table>')
for a, b in TEXT_ROWS:
    w(f'<tr><td>{E(a)}</td><td>{E(b)}</td></tr>')
w('</table></div><div><p class="eyebrow">Цвета (измерены)</p><div class="sw">')
for c, t in TEXT_COLORS:
    w(f'<div><i style="background:{c}"></i><span class="hex">{c}</span> {E(t)}</div>')
w('</div></div></div><p class="note">Полная версия: <code>competitor_thumbnail_project/style_dna.md</code> и <code>text_style_analysis.md</code> в репозитории.</p></section>')

w('<section><h2>Топ-5 самых сильных</h2><div class="top">')
for i, (n, why) in enumerate(TOP, 1):
    v = meta[n]
    r = ratio(v)
    w(f'<div class="toprow"><img src="img/{n}.jpg" alt="Превью #{n}: {E(v["title"])}" loading="lazy">'
      f'<div><div class="rank">{i}</div><h3>#{n} · {E(v["title"])}</h3>'
      f'<p class="meta">{E(v["channel"])} · {fmt_views(v["views"])} · {r:.0f}× к подписчикам</p><p>{E(why)}</p></div></div>')
w('</div><p class="note">Вне топа: #40 «NO CLOTHES?» (270×) и #47 (151×) держатся на «запретной» теме и блюре. Это рискованно для рекламы.</p></section>')

w('<section><h2>Слабые места конкурентов</h2><div class="weak">')
for h, t in WEAK:
    w(f'<div><h3>{E(h)}</h3><p>{t}</p></div>')
w('</div></section>')

w('<section><h2>Чек-лист перед публикацией</h2><ul class="check">')
for i, t in enumerate(CHECK, 1):
    w(f'<li><label for="ck{i}"><input type="checkbox" id="ck{i}"> <span>{E(t)}</span></label></li>')
w('</ul></section>')

w('<section id="ideas"><h2>5 идей для твоего канала</h2>'
  '<div class="heroref"><img src="img/hero.jpg" alt="Лист персонажа: кудрявый парень в красном худи"><div style="display:grid;gap:8px">'
  '<p><strong>Прикрепляй этот лист персонажа к каждой генерации</strong> в ChatGPT — промпты ссылаются на него как на референс лица.</p>'
  '<p class="note">Фирменные цвета героя: худи <span class="hex"><i style="background:#E40911"></i>#E40911</span>, волосы <span class="hex"><i style="background:#934025"></i>#934025</span>, кожа <span class="hex"><i style="background:#FDBE8F"></i>#FDBE8F</span>. Фон делаем холодным (индиго, бирюза), чтобы красное худи выделялось.</p>'
  '</div></div>')
for i, idea in enumerate(ideas):
    w(f'<div class="idea"><h3>{E(idea["head"])}</h3><ul>')
    for k, val in idea['bullets']:
        w(f'<li><strong>{E(k)}:</strong> {md_inline(val)}</li>')
    w(f'</ul><div class="prompt"><pre id="p{i}">{E(idea["prompt"])}</pre></div>'
      f'<div class="btns"><button type="button" data-copy="p{i}">Копировать промпт</button>'
      f'<button type="button" class="ghost" data-expand="p{i}">Развернуть</button></div></div>')
w(f'<div class="idea"><h3>Negative prompt (общий для всех)</h3><div class="prompt"><pre id="pneg">{E(neg)}</pre></div>'
  f'<div class="btns"><button type="button" data-copy="pneg">Копировать</button></div></div></section>')

w('<section id="all"><h2>Все 60 превью</h2><div class="filters" role="group" aria-label="Фильтр по стилю">'
  '<button type="button" data-f="all" aria-pressed="true">Все</button>')
for k in ['A', 'B', 'B2', 'C', 'D']:
    w(f'<button type="button" data-f="{k}" aria-pressed="false">{k} · {E(CLUSTERS[k])}</button>')
w('<button type="button" data-sort="views" aria-pressed="false">Сортировать по просмотрам</button></div><div class="grid" id="grid">')
for n, v in sorted(meta.items()):
    a, m = v['a'], v['m']
    r = ratio(v)
    vi = to_int(v['views']) or 0
    pal = ''.join(f'<i style="background:{c}"></i>' for c, p in m['palette'][:6])
    w(f'<article class="card" data-cl="{a["cl"]}" data-n="{n}" data-v="{vi}">'
      f'<a href="https://youtu.be/{v["id"]}" target="_blank" rel="noopener"><img src="img/{n}.jpg" alt="Превью #{n}" loading="lazy"></a>'
      f'<div class="bd"><div class="m"><span>#{n}</span><span class="chip c{a["cl"]}">{a["cl"]}</span><span>{E(v["channel"])}</span>'
      f'<span>{fmt_views(v["views"])}{f" · {r:.0f}×" if r else ""}</span></div>'
      f'<div class="t">{E(v["title"])}</div><div class="pal">{pal}</div>'
      f'<p class="q"><b>На превью:</b> {E(a["scene"])}</p>'
      f'<p class="q"><b>Текст:</b> {E(a["text"])}</p>'
      f'<p class="q"><b>Почему кликают:</b> {E(a["hook"])}</p></div></article>')
w('</div></section>')
w('<p class="foot">Данные: превью maxres с YouTube, цвета измерены скриптом (median-cut), просмотры сняты 29.11.2026. '
  'Полные разборы — <code>competitor_thumbnail_project/thumbnail_analysis.md</code>.</p></div>')
w('''<script>
document.addEventListener('click', function (e) {
  var b = e.target.closest('button'); if (!b) return;
  if (b.dataset.copy) {
    var pre = document.getElementById(b.dataset.copy);
    var done = function () { var t = b.textContent; b.textContent = 'Скопировано'; setTimeout(function () { b.textContent = t; }, 1500); };
    var fallback = function () { var r = document.createRange(); r.selectNodeContents(pre); var s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Выделено — нажми Ctrl+C'; };
    try { navigator.clipboard.writeText(pre.textContent).then(done, fallback); } catch (err) { fallback(); }
  } else if (b.dataset.expand) {
    var p = document.getElementById(b.dataset.expand); p.classList.toggle('open');
    b.textContent = p.classList.contains('open') ? 'Свернуть' : 'Развернуть';
  } else if (b.dataset.f) {
    document.querySelectorAll('[data-f]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    document.querySelectorAll('#grid .card').forEach(function (c) { c.hidden = !(b.dataset.f === 'all' || c.dataset.cl === b.dataset.f); });
  } else if (b.dataset.sort) {
    var on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on ? 'true' : 'false');
    var g = document.getElementById('grid');
    Array.prototype.slice.call(g.children).sort(function (x, y) { return on ? (+y.dataset.v - +x.dataset.v) : x.dataset.n.localeCompare(y.dataset.n); })
      .forEach(function (c) { g.appendChild(c); });
  }
});
</script>''')

open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write('\n'.join(P))
print('ok', len(ideas), 'ideas')
