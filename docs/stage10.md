# Проверка метода zrav без R5 C

Продолжение 8a8abe0. Целевая серия этапа 9 ещё отсутствует. Получен один публичный контрольный файл **EOS R5**, опубликованный самим владельцем. Он позволяет проверить структурные предположения декодера на реальном входе. По нему нельзя восстановить VIDEO Sensor Mode модели R5 C.

## Результат на байтах

Проверена ревизия zrav 7e46a145b875b51c057428ae2ae757c240a970b1. В дереве этого коммита пять файлов, включая исходник декодера, без двух примеров CSD, упомянутых в README. Прочитан исходник и локально запущены только функции чтения. В модели zrav заголовок занимает 40 байт, каждая запись 20 байт, завершение файла 4 байта. Декодер извлекает 12-битный SID и четыре значения из тела записи. KNOWN_SIDS пуст. Сравнение привязывается к порядковому номеру записи, пропускает позиции, существующие только в одном файле. Семантика последних четырёх байтов экспериментом не установлена. [Исходник фиксированной ревизии](https://github.com/zrav/canon-camera-settings/blob/7e46a145b875b51c057428ae2ae757c240a970b1/decode_csd.py)

| Вход | Результат |
|---|---|
| Авторский CAMSET01.CSD от R5 | 394464 байта. Все 19721 записей имеют префикс FF FF. В заголовке размер 315536, ровно 16 байт тела на запись. Дата календарно корректна, остаток нулевой. По правилу upstream 16978 записей пусты и 2743 активны. |
| Отрицательный контроль — сам исходник decode_csd.py, 9014 байт | Upstream успешно вернул 448 активных записей для текста Python. У независимой проверки шесть признаков не выполнены, подходящих префиксов 0/448, остаток 10 байт. |

Ни один декодированный параметр контрольного файла не публикуется. SHA-256 источника и численные признаки в [отчёте](../reports/stage10-r5-photo-control.json). [Страница автора](https://www.kenrockwell.com/canon/eos-r/r5.htm) · [Исходный CSD](https://www.kenrockwell.com/canon/eos-r/images/r5/setups/2021-04-02/CAMSET01.CSD)

## Воспроизведение

Из корня проекта в новой временной директории:
```sh
d=$(mktemp -d)
git clone -q https://github.com/zrav/canon-camera-settings "$d/upstream"
git -C "$d/upstream" checkout -q 7e46a145b875b51c057428ae2ae757c240a970b1
curl -fLsS https://www.kenrockwell.com/canon/eos-r/images/r5/setups/2021-04-02/CAMSET01.CSD -o "$d/R5.CSD"
python tools/check_csd_layout.py "$d/R5.CSD" > "$d/report.json"
diff reports/stage10-r5-photo-control.json "$d/report.json"
python tools/check_csd_layout.py "$d/upstream/decode_csd.py"
PYTHONPATH="$d/upstream" python - "$d/R5.CSD" "$d/upstream/decode_csd.py" <<'PY'
from pathlib import Path
import sys
from decode_csd import parse_file, active_records
for name in sys.argv[1:]:
    records = parse_file(Path(name))["records"]
    print(len(records), len(active_records(records)))
PY
```

Скрипт проверяет сходство с конкретной раскладкой, не идентифицирует модель, происхождение, назначение SID или подлинность. Несовпадение допускает иной формат VIDEO. Если пять сохранений получены, сначала сопоставить файлы по относительным путям и SHA-256. Для каждого общего компонента применить sensor_mode.py из [этапа 9](stage9.md), для гипотезы CSD — check_csd_layout.py. При положительном результате отдельно проверить постоянство позиций и меток на отложенных сохранениях. Только после этого рассматривать декодирование отдельных записей. В отчёт для передачи не включать raw, значения, пути пользователя или сетевые настройки.

## Где искали целевые входы

Canon документирует экспорт через Transfer Menu/CP. Владелец в Canon Community отдельно называет PRIVATE для VIDEO и CAMSET01 для PHOTO. Содержимое PRIVATE в виде проверяемого архива от R5 C 1.1.3.1 в просмотренных источниках получить не удалось. Само имя папки недостаточно: под ней могут находиться и другие данные, например аудио. Файл отдельного Custom Picture не заменяет меню. [Canon Quick Start](https://www.usa.canon.com/bin/canon/downloadasset?path=%2Fcontent%2Fdam%2Fcanon-assets%2Fproduct-assets%2FCameras%2Fcinema-eos-cameras%2Fcinema-eos%2Feos-r5-c%2Fresources%2FEOS_R5_C_Quick-Start_Guide_Video.pdf) · [Обсуждение владельца](https://community.usa.canon.com/t5/Professional-Video/Save-restore-VIDEO-settings-on-R5-C-to-SD-card/td-p/564247)

Новая подборка R5 C с доступными ссылками 8K/4K в EOSHD исключена по описанию самого автора: все опубликованные видео обработаны в Premiere с EOS VR Utility. Также проверены описания VR180Film и примера апскейла. Происхождение камерного HEVC, требуемого для сравнения SPS, там не подтверждено. Новых измерений HEVC R5 C нет. [EOSHD, примечание автора в конце первого сообщения](https://www.eoshd.com/comments/topic/62284-r5c-vr-test-footage-with-canon-52mm-28l-fisheye-vr-lens/) · [VR180Film](https://www.reddit.com/r/VR180Film/comments/1jkxl8v) · [Пример апскейла](https://www.michaelverdi.com/16k-upscale/)

Следующий эксперимент без собственной камеры — [запросить пять штатных сохранений у другого владельца](owner-request.md). Согласия владельца пока нет. Даже один оригинальный экспорт позволит определить состав PRIVATE и проверить структурную гипотезу. Только размеченная серия проверит корреляцию с режимом. Чтобы связать найденное поле с окном матрицы, по-прежнему понадобится независимое свидетельство о потребителе параметра в VIDEO. Прошивки повторно не анализировались.
