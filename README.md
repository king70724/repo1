# Танковый бой

2D-игра на Python и Pygame. Запускается в полноэкранном режиме с разрешением
1920 × 1080.

## Запуск

```powershell
python -m pip install -r requirements.txt
python src/main.py
```

Файл `code.py` оставлен как совместимый способ запуска старой версии.

Для фоновой музыки игра ожидает два MP3-файла в папке `Downloads` пользователя:
`Ozoda_Nursaidova_Ko_k_jiguli.mp3` и
`Asxat_Targyn_Mariia_Magdalena_Toi_xit.mp3`.

## Управление

- WASD или стрелки — движение
- Мышь и левая кнопка — прицеливание и стрельба
- R — перезарядка
- Q — замедляющая мина
- P или пробел — пауза
- M — переключение музыки
- ESC — выход

## Структура

- `src/main.py` — точка входа
- `src/game.py` — игровой цикл, меню, интерфейс и игровая логика
- `src/settings.py` — настройки поля и препятствий
- `src/player.py` — танки, снаряды и мины
- `src/enemy.py` — противники и их состояние ИИ
- `assets/images/`, `assets/sounds/`, `assets/fonts/` — игровые ресурсы
