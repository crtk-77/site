# TAIC Center (TAICC) — сайт Центра развития технологий и кооперации

Сайт-визитка на двух языках: русская версия — `index.html`, английская — `en/index.html`.
Цвета и шрифты (Wix Madefor) — в стиле МКПП (ic-ie.com).

## Как поменять тексты

1. Отредактируйте `content/ru.json` и/или `content/en.json`.
2. Запустите сборку (нужен только Python 3, без библиотек):

   ```bash
   python3 build.py
   ```

3. Закоммитьте изменения — GitHub Pages опубликует их автоматически.

`build.py` также рисует логотип TAICC: `assets/img/logo.svg`, `logo-white.svg`, `favicon.svg`.

## Структура

- `content/` — тексты RU / EN
- `assets/css/style.css` — стили (цвета в начале файла)
- `assets/js/main.js` — мобильное меню и анимированный глобус на первом экране
- `assets/img/` — логотипы TAICC и логотип партнёра (МКПП)
- Сайт работает на GitHub Pages по адресу https://taic.center (файл CNAME). DNS домена — в Selectel (a–d.ns.selectel.ru), почта — nicmail.ru.
