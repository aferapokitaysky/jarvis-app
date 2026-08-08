# 🌌 JARVIS Gesture Overlay

<p align="center">
  <a href="#english"><b>English 🇬🇧</b></a> | 
  <a href="#русский"><b>Русский 🇷🇺</b></a>
</p>

---

# English

**JARVIS Gesture Overlay** is a high-tech, touchless macOS system-control interface that uses hand gestures, a standard webcam, Google MediaPipe, and native macOS graphics frameworks (Cocoa/PyObjC).

Unlike bulky OpenCV window solutions, JARVIS operates entirely in the background. It displays only a **native HUD interface** and a **holographic virtual keyboard** floating on top of all applications, allowing you to use Chrome, VS Code, or Terminal uninterrupted while managing your computer through air gestures.

---

## ✨ Features

*   **Capsule HUD (Dynamic Island Style):** A sleek capsule-shaped bar utilizing native macOS vibrancy blur (`NSVisualEffectView` with UltraDark material). It displays FPS, tracking status, and active modes, floating securely below the screen notch.
*   **Ghost Mode Keyboard:** A transparent virtual keyboard panel rendering at the bottom of your screen with a 30% opacity camera feed overlay. This ensures your physical hand gestures line up perfectly with the on-screen keys.
*   **Holographic Cursor:** A cyan-glowing interactive cursor that matches your index finger coordinates, changing color (white to red) on mouse clicks.
*   **Multithreaded Performance:** The webcam capture and MediaPipe gesture detection run on a dedicated background thread (`vision_loop`), leaving the Cocoa event loop to render the UI smoothly at 60 FPS.
*   **Precision Coordinate Smoothing:** Powered by `PrecisionSmooth`, an advanced smoothing algorithm that utilizes a noise gate and dynamic interpolation (scaling alpha based on motion speed) to eliminate hand jitters.

---

## 🛠️ Project Architecture

```bash
jarvis-app/
├── jarvis.py             # Main entrypoint (launches Cocoa GUI & MediaPipe threads)
├── vision.py             # Legacy debug script using a standard OpenCV window
├── requirements.txt      # Python dependencies
├── .gitignore            # Git exclusion rules (cache, system files, and model binaries)
├── core/                 # Core computer vision & system logic
│   ├── __init__.py
│   ├── config.py         # Frame resolutions & model path configurations
│   ├── detectors.py      # MediaPipe Hand Landmarker initialization/cleanup
│   ├── gestures.py       # Distance-based mathematical gesture recognizers
│   ├── hud.py            # High-precision FPS counter
│   ├── smooth.py         # PrecisionSmooth coordinate filter
│   └── state.py          # Thread-safe global state manager (AppState)
├── modes/                # Translation of gestures to OS actions
│   ├── __init__.py
│   └── control.py        # Coordinate projection, click simulation & virtual keyboard typing
├── ui/                   # Native macOS UI components (Cocoa)
│   ├── __init__.py
│   └── overlay_mac.py    # Overlay windows, HUDView, KeyboardView & Event Monitors
└── models/               # Directory for heavy MediaPipe models
    └── hand_landmarker.task
```

---

## 🚀 Quick Start

### 1. Requirements
*   **OS:** macOS (required to compile and render the native Cocoa HUD).
*   **Python:** Python 3.10 or newer.
*   **Hardware:** Internal or external webcam.

### 2. Install Dependencies
Clone the repository and install the required modules:
```bash
pip3 install -r requirements.txt
```

> [!NOTE]
> Main libraries used:
> * `mediapipe` — Hand landmarks tracking
> * `opencv-python` — Camera capture and frame manipulation
> * `numpy` — Frame array processing
> * `pyautogui` — Keyboard & mouse event simulation
> * `pyobjc-framework-Cocoa` — macOS native window handling and styling

### 3. Grant macOS System Permissions
Due to macOS security guidelines, you must manually grant the following permissions:
1.  **Camera access:** System Settings ➔ Privacy & Security ➔ Camera (Enable for your Terminal / IDE).
2.  **Accessibility access:** System Settings ➔ Privacy & Security ➔ Accessibility. Add and enable your Terminal (or IDE) to allow the PyAutoGUI library to move the mouse cursor and simulate clicks.

### 4. Neural Network Models
MediaPipe Hand Landmarker requires a pretrained model file.
*   Save the model file as: `models/hand_landmarker.task`.
*   If the model is missing, download it from the official Google MediaPipe guidelines and copy it to the `models/` directory.

### 5. Running the Application
To run the standard overlay HUD mode:
```bash
python3 jarvis.py
```

To run the legacy OpenCV debug view (without the native overlay):
```bash
python3 vision.py
```

---

## 🖐️ Gestures & Controls

JARVIS distinguishes control inputs between your left and right hands:

| Gesture | Hand | Action |
| :--- | :--- | :--- |
| **Index finger pointing up** | Right hand | **Cursor Movement:** Projects the tip of your index finger onto the on-screen touchpad zone. |
| **"OK" sign (Pinch)** | Left hand | **Toggle Keyboard:** A quick pinch (connecting thumb and index finger) shows or hides the virtual keyboard panel. |
| **Closed Fist** | Left hand | **Click / Press:** <br>• *With keyboard hidden:* Sends a left mouse click at current cursor coordinates.<br>• *With keyboard visible:* Activates the key currently hovered by the holographic cursor. |

### Virtual Touchpad Zone
To prevent sudden mouse jumps, cursor movements are only tracked when your pointing finger is inside the virtual zone defined in the camera feed by `TOUCHPAD = (0.125, 0.167, 0.875, 0.667)`.

---

## ⌨️ Holographic Keyboard

The virtual keyboard features 3 main key rows and specialty keys:
*   `⌫` (labeled `<`) — Backspace.
*   `SPACE` (labeled `SPC`) — Spacebar.
*   `↵` (labeled `ENT`) — Enter.

When the cursor hovers over a key, the key lights up in a vibrant Magenta glow and thickens its border, signaling it is ready to be pressed by squeezing your left fist.

---

## 🛑 Stopping the System

*   **Global Hotkey:** Press **⌥⌘J** (Option + Command + J) from any application. The Cocoa Global Event Monitor captures this keypress and safely terminates the loops.
*   **Terminal:** Send `Ctrl+C` in your terminal window. Signal handlers catch `SIGINT`/`SIGTERM` to safely release the camera.

---

## 🔍 Troubleshooting

1.  **`ImportError` loading `ui.overlay_mac`:**
    *   *Cause:* You are either not on macOS or PyObjC is not properly installed.
    *   *Fix:* Verify you are running on a Mac and run `pip3 install pyobjc-framework-Cocoa`.
2.  **Camera is on, but mouse does not move:**
    *   *Cause:* Terminal/IDE lacks Accessibility permissions.
    *   *Fix:* Check System Settings ➔ Privacy & Security ➔ Accessibility and make sure your Terminal/IDE is turned on.
3.  **Low Tracking Frame Rates (FPS):**
    *   *Cause:* Poor environmental lighting or thermal throttling.
    *   *Fix:* Ensure your hands are well lit. MediaPipe processes frames on the CPU; check background tasks that might be draining resources.

---

<br>

# Русский

**JARVIS Gesture Overlay** — это высокотехнологичная система бесконтактного управления macOS с помощью жестов рук, использующая веб-камеру, Google MediaPipe и нативные графические компоненты macOS (Cocoa/PyObjC).

В отличие от стандартных решений с громоздкими окнами предпросмотра OpenCV, JARVIS работает в фоновом режиме, отображая лишь **нативный HUD-интерфейс** и **виртуальную клавиатуру** прямо поверх всех окон. Вы можете продолжать работу в браузере, терминале или IDE, управляя системой движениями рук в воздухе.

---

## ✨ Основные особенности

*   **HUD-Панель (Capsule HUD):** Навеянная концепцией *Dynamic Island*, изящная полупрозрачная плашка с нативным эффектом размытия (`NSVisualEffectView` с материалом UltraDark), которая отображает статус отслеживания, FPS и активные режимы. Она располагается ниже выреза (Notch) экрана и всегда находится поверх остальных окон.
*   **Режим призрачной клавиатуры (Ghost Mode Keyboard):** Голографическая экранная клавиатура в нижней части экрана с эффектом прозрачности, поверх которой рендерится 30% полупрозрачный поток с камеры. Это позволяет идеально соотносить положение ваших рук с кнопками на экране.
*   **Голографический курсор:** Интерактивный курсор с эффектом свечения (Outer Glow) и изменением цвета при клике, точно передающий координаты вашего указательного пальца на виртуальном поле.
*   **Многопоточная архитектура:** Захват видеопотока и обработка нейросетью MediaPipe выполняются в фоновом Python-потоке (`vision_loop`), тогда как нативный интерфейс macOS отрисовывается в основном потоке Cocoa с частотой обновления 60 кадров/сек.
*   **Плавность и точность (PrecisionSmooth):** Умный алгоритм сглаживания координат с динамической фильтрацией шумов (Noise Gate) и переменным коэффициентом интерполяции для подавления дрожания рук без увеличения задержки (latency).

---

## 🛠️ Архитектура проекта

```bash
jarvis-app/
├── jarvis.py             # Главная точка входа. Запуск GUI и фонового потока MediaPipe
├── vision.py             # Устаревший отладочный скрипт с обычным окном OpenCV
├── requirements.txt      # Зависимости проекта
├── .gitignore            # Правила игнорирования Git (включая тяжелые файлы моделей)
├── core/                 # Ядро системы управления и детекции
│   ├── __init__.py
│   ├── config.py         # Настройки разрешений камеры и путей к моделям
│   ├── detectors.py      # Инициализация и закрытие стека MediaPipe Hand Landmarker
│   ├── gestures.py       # Алгоритмы распознавания жестов на основе расстояний между ориентирами
│   ├── hud.py            # Высокоточный счетчик кадров в секунду (FPS Counter)
│   ├── smooth.py         # Алгоритм PrecisionSmooth для фильтрации координат мыши
│   └── state.py          # Потокобезопасное хранилище глобального состояния (AppState)
├── modes/                # Уровень бизнес-логики и управления событиями
│   ├── __init__.py
│   └── control.py        # Обработка жестов, логика движения курсора и эмуляция кликов/клавиатуры
├── ui/                   # Интерфейсная часть (macOS Native HUD & Keyboard)
│   ├── __init__.py
│   └── overlay_mac.py    # Рендеринг через PyObjC/AppKit (HUDView, KeyboardView, OverlayController)
└── models/               # Каталог для бинарных нейросетевых моделей MediaPipe
    └── hand_landmarker.task
```

---

## 🚀 Быстрый старт

### 1. Системные требования
*   **Операционная система:** macOS (требуется для компиляции и работы native Cocoa HUD).
*   **Версия Python:** Python 3.10 или новее.
*   **Оборудование:** Встроенная или внешняя веб-камера.

### 2. Установка зависимостей
Склонируйте репозиторий и установите необходимые библиотеки:
```bash
pip3 install -r requirements.txt
```

> [!NOTE]
> Основные используемые библиотеки:
> * `mediapipe` — трекинг кистей рук и ключевых точек
> * `opencv-python` — захват кадров с камеры
> * `numpy` — обработка массивов кадров
> * `pyautogui` — эмуляция системных событий мыши и клавиатуры
> * `pyobjc-framework-Cocoa` — создание прозрачных окон и рендеринг HUD средствами macOS

### 3. Настройка прав конфиденциальности macOS
Для корректной работы JARVIS необходимы следующие права доступа (система запросит их автоматически при первом запуске, либо настройте вручную):
1.  **Доступ к камере (Camera):** Системные настройки ➔ Конфиденциальность и безопасность ➔ Камера (разрешите вашему терминалу/IDE доступ).
2.  **Доступность (Accessibility):** Системные настройки ➔ Конфиденциальность и безопасность ➔ Универсальный доступ. Добавьте и активируйте приложение Терминал (или вашу IDE), чтобы скрипт мог программно управлять курсором мыши и отправлять нажатия клавиш.

### 4. Нейросетевые модели
Для работы детектора рук MediaPipe используется предобученная модель `hand_landmarker.task`.
*   Файл модели должен располагаться по пути: `models/hand_landmarker.task`.
*   Если модель отсутствует, скачайте её с официального сайта Google MediaPipe и сохраните в папку `models/`.

### 5. Запуск
Для запуска полноценного режима с наложением HUD и виртуальной клавиатуры поверх экрана выполните:
```bash
python3 jarvis.py
```

Для запуска устаревшего отладочного режима с окном предварительного просмотра OpenCV:
```bash
python3 vision.py
```

---

## 🖐️ Карта жестов и Управление

Система использует интеллектуальное разделение ролей для правой и левой рук:

| Жест | Рука | Выполняемое действие |
| :--- | :--- | :--- |
| **Указательный палец вверх** | Правая рука | **Движение курсора:** Положение кончика пальца проецируется на виртуальную зону тачпада на экране. |
| **Жест "OK" (Pinch)** | Левая рука | **Переключение клавиатуры:** Быстрое pinch-движение (сведение большого и указательного пальцев) левой руки включает или выключает экранную клавиатуру. |
| **Сжатый кулак (Fist)** | Левая рука | **Клик / Нажатие:** <br>• *Если клавиатура скрыта:* Одинарный левый клик мыши по текущим координатам курсора.<br>• *Если клавиатура активна:* Нажатие на клавишу, над которой в данный момент парит голографический курсор. |

### Зона тачпада (Touchpad Zone)
Для предотвращения случайных рывков мыши, перемещение курсора активируется только тогда, когда указательный палец находится в пределах виртуальной сенсорной панели, настроенной в кадре камеры по координатам `TOUCHPAD = (0.125, 0.167, 0.875, 0.667)`.

---

## ⌨️ Виртуальная клавиатура

Экранная клавиатура состоит из трех рядов клавиш с поддержкой спецклавиш:
*   `⌫` (клавиша `<`) — Backspace (удаление символа).
*   `SPACE` (клавиша `SPC`) — Пробел.
*   `↵` (клавиша `ENT`) — Enter (перенос строки / отправка).

При наведении голографического курсора на клавишу она подсвечивается ярким пурпурным цветом (Magenta Glow) и увеличивает толщину обводки, сигнализируя о готовности к нажатию жестом левого кулака.

---

## 🛑 Выход из программы

Вы можете безопасно завершить работу приложения, освободив камеру и ресурсы детектора:
1.  **Глобальное сочетание клавиш:** Нажмите **⌥⌘J** (Option + Command + J) в любом месте операционной системы. Событие перехватывается глобальным монитором Cocoa.
2.  **Консоль:** Нажмите **Ctrl+C** в окне терминала, где запущен скрипт. Сигналы `SIGINT` и `SIGTERM` обрабатываются корректно, гарантируя чистое закрытие камеры и потоков.

---

## 🔍 Устранение неполадок (Troubleshooting)

1.  **Ошибка `ImportError` при загрузке `ui.overlay_mac`:**
    *   *Причина:* Запуск производится не на macOS, либо не установлены пакеты PyObjC.
    *   *Решение:* Убедитесь, что вы работаете на Mac, и выполните `pip3 install pyobjc-framework-Cocoa`.
2.  **Камера включается, но курсор не реагирует:**
    *   *Причина:* Не выданы права на Универсальный доступ (Accessibility) для терминала.
    *   *Решение:* Перейдите в Системные настройки ➔ Конфиденциальность и безопасность ➔ Универсальный доступ и включите переключатель для вашего приложения терминала/IDE.
3.  **Низкий FPS трекинга:**
    *   *Причина:* Недостаточное освещение или работа процессора в режиме энергосбережения.
    *   *Решение:* Обеспечьте хорошее освещение рук. MediaPipe оптимизирован для работы на CPU, но при сильной нагрузке фоновых задач FPS может проседать.
