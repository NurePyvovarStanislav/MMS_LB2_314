Мультимедіа-системи. Лабораторна робота № 2
Пивовар С. Є., ПЗПІ-23-9

ПЕРЕГЛЯД РЕЗУЛЬТАТІВ
Відкрийте папку results. Для перегляду зображень, журналу та готового
відео встановлювати Python і завантажувати ваги не потрібно.
Після повторного запуску відповідні результати перезаписуються.

ЗАПУСК У WINDOWS
1. Розпакуйте архів і двічі клацніть RUN.bat.
   Використовується встановлений Python 3.14 x64.
2. Після підготовки середовища введіть 4 та натисніть Enter.
   Для виходу введіть 0.

Меню
   1 — класифікація фотографії
   2 — виявлення об’єктів, зміна порога, фільтр та вимірювання часу
   3 — відео з рамками та журнал за кадрами
   4 — усі три програми послідовно

Для першого запуску потрібен інтернет. setup_lab.py створить .venv,
встановить залежності для CPU та викличе models.py для завантаження
двох файлів ваг (разом 335 МіБ додатково до пакетів Python).
Після завантаження програма перевірить контрольні суми SHA-256.
Якщо встановлення перервалося, запустіть RUN.bat ще раз.
Команда для ручного запуску з папки проєкту — py -3.14 run.py.

ОКРЕМІ КОМАНДИ ПІСЛЯ ВСТАНОВЛЕННЯ (cmd, Windows)
.venv\Scripts\python.exe classify.py
.venv\Scripts\python.exe detect.py --threshold 95
.venv\Scripts\python.exe detect.py --benchmark
.venv\Scripts\python.exe video.py --threshold 70
.venv\Scripts\python.exe detect.py "C:\Labs\photo.jpg" --threshold 70

ЩО ЗБЕРІГАЮТЬ ПРОГРАМИ
classify.py — top5.json з оцінками п’яти класів ImageNet.
detect.py — photo_30, photo_70, photo_95 (JPG і JSON), dog_only.jpg.
З параметром --benchmark додаються speed.json і три зображення speed_*.
У speed.py параметр detection_speed змінює розмір входу YOLOv3.
Це власна реалізація, адже loadModel() ImageAI 3.0.3 не має цього аргументу.
Результати замірів часу залежать від процесора і навантаження.
video.py — detected.mp4 (H.264), frame_*.jpg, console.txt, frames.json
і seconds.csv. У таблиці наведено середню кількість рамок на кадр
за кожну повну секунду тестового відео. Один об’єкт може повторюватися
на багатьох кадрах. Експортується відеоряд без звуку.

СЕРЕДОВИЩЕ
ImageAI 3.0.3 працює з PyTorch. Для обробки даних на диску використано
OpenCV без графічних вікон. TensorFlow і Keras із методичних вказівок
перевірялися окремо у вихідному середовищі Python 3.12.
Для трьох програм на Python 3.14 ці дві бібліотеки не потрібні.
У папці results містяться початкові результати зі звіту.

ДЖЕРЕЛА
Фото data/dog.jpg — приклад із Darknet
https://github.com/pjreddie/darknet/blob/master/data/dog.jpg
Відео data/street.mp4 — перші 6 с прикладу OpenCV, перекодовано в H.264
https://github.com/opencv/opencv/blob/4.x/samples/data/vtest.avi
ResNet-50 (IMAGENET1K_V2), офіційні ваги TorchVision
https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.resnet50.html
https://download.pytorch.org/models/resnet50-11ad3fa6.pth
YOLOv3, офіційні ваги ImageAI
https://github.com/OlafenwaMoses/ImageAI/releases/download/3.0.0-pretrained/yolov3.pt
Бібліотека ImageAI
https://github.com/OlafenwaMoses/ImageAI
