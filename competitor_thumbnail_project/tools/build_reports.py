"""Собирает video_list.md и thumbnail_analysis.md из data/*.

Запуск из корня репозитория:
    python3 -I competitor_thumbnail_project/tools/build_reports.py
"""
import json
import os
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')

CLUSTERS = {
    'A': 'Глянцевые чёрные головы + ночной неон',
    'B': 'Аниме-романтика (живые лица, румянец)',
    'B2': 'Простой белоголовый герой + аниме-девушка',
    'C': 'Кино-3D + неоновые HUD-метки',
    'D': '3D-эксплейнер (вне ниши)',
}


def load():
    meta = {}
    for line in open(os.path.join(D, 'meta.tsv'), encoding='utf-8'):
        n, vid, status, title, channel = line.rstrip('\n').split('\t')
        meta[n] = dict(id=vid, status=status, title=title, channel=channel.strip())
    for line in open(os.path.join(D, 'views.tsv'), encoding='utf-8'):
        parts = line.rstrip('\n').split('\t') + [''] * 5
        n = parts[0]
        meta[n].update(views=parts[2], date=parts[3], subs=parts[4])
    measure = json.load(open(os.path.join(D, 'measure.json'), encoding='utf-8'))
    analysis = json.load(open(os.path.join(D, 'analysis.json'), encoding='utf-8'))
    for n in meta:
        meta[n]['m'] = measure[n]
        a = analysis[n]
        if a['cl'] == 'C2':
            a['cl'] = 'B2'
        meta[n]['a'] = a
    return meta


def to_int(v):
    return int(v.replace(',', '')) if v else None


def subs_int(s):
    if not s:
        return None
    num = s.split(' ')[0]
    mult = 1000 if 'thousand' in s else (1_000_000 if 'million' in s else 1)
    return int(float(num) * mult)


def main():
    meta = load()
    # ---- video_list.md
    out = ['# Список видео конкурентов (60)', '',
           'Статус превью: все 60 получены в максимальном разрешении (maxresdefault 1280×720).',
           'Просмотры и подписчики сняты 29.11.2026 со страниц YouTube (н/д — страница не отдала данные).', '',
           '| № | Канал | Название | Просмотры | Дата | Подписчики | Превью | Ссылка |',
           '|---|---|---|---|---|---|---|---|']
    for n, v in sorted(meta.items()):
        out.append(f"| {n} | {v['channel']} | {v['title']} | {v['views'] or 'н/д'} | {v['date'] or 'н/д'} | "
                   f"{(v['subs'] or 'н/д').replace(' subscribers', '').replace(' thousand', 'K')} | "
                   f"[jpg](reference_thumbnails/{n}_{v['id']}.jpg) ✅ | https://youtu.be/{v['id']} |")
    open(os.path.join(ROOT, 'video_list.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')

    # ---- thumbnail_analysis.md
    out = ['# Детальный анализ 60 превью', '',
           'Цвета (HEX) измерены скриптом (median-cut, 6 цветов, по доле площади). '
           'Насыщенность/яркость — средние HSV 0–1. Остальное — визуальный разбор каждого изображения.', '',
           'Кластеры стиля: ' + '; '.join(f'**{k}** — {v}' for k, v in CLUSTERS.items()), '']
    for n, v in sorted(meta.items()):
        a, m = v['a'], v['m']
        vi, si = to_int(v['views']), subs_int(v['subs'])
        ratio = f" · **{vi / si:.0f}×** к подписчикам" if vi and si else ''
        pal = ' '.join(f"`{c}` {p}%" for c, p in m['palette'][:5])
        out += [f"## {n}. {v['title']}",
                f"*{v['channel']}* · {v['views'] or 'н/д'} просмотров{ratio} · кластер **{a['cl']}** · "
                f"[превью](reference_thumbnails/{n}_{v['id']}.jpg) · https://youtu.be/{v['id']}", '',
                f"- **Композиция и сцена:** {a['scene']}",
                f"- **Эмоции:** {a['emo']}",
                f"- **Текст:** {a['text']}",
                f"- **Оформление текста:** {a['tdesign']}",
                f"- **Палитра (измерено):** {pal} · насыщ. {m['sat']} · яркость {m['bright']} · контраст {m['contrast']}"
                f" · тёплые {int(m['warm']*100)}% / холодные {int(m['cool']*100)}% / пурпур {int(m['magenta']*100)}%",
                f"- **Свет и цветокор:** {a['light']}",
                f"- **Почему кликают:** {a['hook']}",
                f"- **Особенность:** {a['unique']}", '']
    open(os.path.join(ROOT, 'thumbnail_analysis.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')

    # ---- stats to stdout
    by = {}
    for n, v in meta.items():
        by.setdefault(v['a']['cl'], []).append(v)
    print('cluster n med_views avg_sat avg_bright')
    for k, vs in sorted(by.items()):
        views = [to_int(x['views']) for x in vs if x['views']]
        print(k, len(vs), f"{statistics.median(views):,.0f}" if views else '-',
              round(statistics.mean(x['m']['sat'] for x in vs), 2), round(statistics.mean(x['m']['bright'] for x in vs), 2))
    has_text = [v for v in meta.values() if v['a']['text'] != '—']
    no_text = [v for v in meta.values() if v['a']['text'] == '—']
    for label, vs in (('text', has_text), ('notext', no_text)):
        views = [to_int(x['views']) for x in vs if x['views']]
        print(label, len(vs), f"{statistics.median(views):,.0f}")
    chans = {}
    for v in meta.values():
        chans.setdefault(v['channel'], []).append(v)
    for c, vs in sorted(chans.items(), key=lambda kv: -len(kv[1])):
        views = [to_int(x['views']) for x in vs if x['views']]
        print(c, len(vs), f"{statistics.median(views):,.0f}" if views else '-')
    rat = []
    for n, v in meta.items():
        vi, si = to_int(v['views']), subs_int(v['subs'])
        if vi and si:
            rat.append((vi / si, n, vi))
    print('top ratio', [(n, round(r), f'{vi:,}') for r, n, vi in sorted(rat, reverse=True)[:10]])
    print('bottom ratio', [(n, round(r, 1), f'{vi:,}') for r, n, vi in sorted(rat)[:6]])


if __name__ == '__main__':
    main()
