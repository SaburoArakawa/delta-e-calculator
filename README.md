# Delta E 2000 Calculator

[![CI](https://github.com/SaburoArakawa/delta-e-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/SaburoArakawa/delta-e-calculator/actions/workflows/ci.yml)

Калькулятор цветовых различий **CIEDE2000** (ΔE00) с графическим интерфейсом на
Tkinter и командной строкой. Поддерживает ввод в **CIELAB**, **sRGB** и **CMYK**,
визуализацию цветов, градиент и историю расчётов.

## Возможности

- Точный расчёт ΔE00 по формуле Sharma, Wu и Dalal (2005).
- Цветовые пространства: CIELAB (D65, 2°), sRGB, CMYK (наивная модель без ICC).
- GUI с выбором цвета из палитры, визуализацией, градиентом и историей расчётов.
- Экспорт истории в CSV.
- CLI для скриптов и пайплайнов.
- Юнит-тесты на 34 эталонных парах CIEDE2000 и проверка конверсий цветов.

## Установка

Нужен Python 3.10+ (Tkinter входит в стандартную поставку Windows/macOS;
на Linux может понадобиться пакет `python3-tk`).

```bash
git clone https://github.com/SaburoArakawa/delta-e-calculator.git
cd delta-e-calculator
python -m pip install -e .
```

Без установки можно запускать прямо из папки проекта.

## Использование

### Графический интерфейс

```bash
python -m delta_e.gui
# или, после установки:
delta-e-gui
```

Либо старый файл для запуска:

```bash
python Delta_E_2000v2.py
```

### Командная строка

```bash
# CIELAB
delta-e --lab1 50 2.6772 -79.7751 --lab2 50 0 -82.7485
# Delta E 2000: 2.0425

# sRGB
delta-e --rgb1 255 0 0 --rgb2 0 0 255

# CMYK (0..100 %)
delta-e --cmyk1 0 100 100 0 --cmyk2 100 0 0 0

# Параметрические веса
delta-e --lab1 50 2.5 0 --lab2 73 25 -18 --kL 2
```

Без установки: `python -m delta_e --lab1 50 0 0 --lab2 55 10 10`.

## Как это работает

ΔE00 вычисляется по стандартной формуле CIEDE2000 с поправками на светлоту,
хроматичность и тон:

```text
ΔE00 = sqrt((ΔL'/(kL·SL))² + (ΔC'/(kC·SC))² + (ΔH'/(kH·SH))²
            + RT · (ΔC'/(kC·SC)) · (ΔH'/(kH·SH)))
```

Код разделён на слои:

| Модуль | Назначение |
| --- | --- |
| `delta_e/core.py` | формула CIEDE2000 |
| `delta_e/conversions.py` | sRGB ↔ XYZ ↔ CIELAB, CMYK |
| `delta_e/cli.py` | командная строка |
| `delta_e/gui.py` | интерфейс Tkinter |

## Тесты

```bash
python -m pip install -e .[dev]
python -m pytest          # или: python -m unittest discover -s tests
```

Тесты сверяют расчёт с 34 эталонными парами из статьи Sharma et al.,
проверяют симметричность, граничные случаи и конверсии цветов.

## Ограничения

- CMYK преобразуется по простой субтрактивной модели: без ICC-профиля это
  экранный предпросмотр, а не цветопроба для печати.
- ΔE00 -- метрика для небольших различий; для очень больших различий
  интерпретация условна.

## Лицензия

[MIT](LICENSE) © Saburo Arakawa
