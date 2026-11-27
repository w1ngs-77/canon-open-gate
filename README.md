# Canon EOS R5 C · настоящее полноформатное видео 3:2

Исследовательский срез от 26.11.2026. Аппаратная осуществимость 8192×5464 при 24p остаётся открытой. Содержимое проекта — исходники анализа, хеши и проверенные наблюдения. Canon FIR и сторонние исполняемые файлы размещаются вне репозитория.

Начать с docs/research.md и docs/open-gate-feasibility.md. Источники — docs/firmware.md и docs/architecture.md. Критерии следующего этапа — docs/risks.md.

## Воспроизведение (Python 3, стандартная библиотека)

Из корня проекта:
```sh
python3 tools/budget.py
python3 tools/inspect_pair.py samples/before.bin samples/after.bin
python3 tools/archive.py ../originals/*.zip
python3 tools/inspect_pair.py ../originals/c400-1051.fir ../originals/c400-later.fir
python3 tools/projects.py
```

Последняя команда обращается к GitHub и отражает текущее состояние веток. Остальные работают офлайн. Для повторения сравнения извлечь VUA6.FIR и VUA9.FIR из соответствующих ZIP в отдельный каталог под именами из команды. В samples лежат два созданных для этого проекта 13-байтовых тестовых файла. Первый содержит 8192×4320, второй 8192×5464, оба с известным смещением 9. Отчёт по ним служит контролем корректности поиска. Объём оперативной памяти для исследования пары — порядка суммы размеров файлов и накладных расходов Python.

## Этап 2

[Новые результаты, происхождение архивов и интерпретация](docs/stage2.md). Воспроизведение на локальных копиях:
```sh
python3 -m unittest discover -s tests -v
python3 tools/fir_layout.py ../originals/r5c.zip
python3 tools/fir_layout.py --compare ../originals/c400-1031.zip ../originals/c400-1051.zip
```

[Этап 3: проверка подписей и границы извлечения кода](docs/stage3.md).

[Этап 4: порты DIGIC X, состав ПО R5 C и время развёртки](docs/stage4.md).

[Этап 5: геометрия оригинальных CRM и контроль сенсора](docs/stage5.md).

[Этап 6: приоритет 4K Canon Log 3 и ограничения кодеков](docs/stage6.md).

[Этап 7: проверка HEVC на реальных потоках и план испытаний](docs/stage7.md).
