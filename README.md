# goit-cs-hw-04

## Опис проекту
Цей проект демонструє різні підходи до пошуку ключових слів у текстових файлах з використанням Python. Реалізовано чотири методи пошуку:

1. **Threading (багатопотоковість)** - використання потоків для паралельної обробки файлів
2. **Threading з буферизацією** - оптимізована версія з буферизованим читанням
3. **Multiprocessing (багатопроцесність)** - використання окремих процесів
4. **Multiprocessing з буферизацією** - оптимізована версія з буферизованим читанням

## Функціональність
- Пошук ключових слів у текстових файлах
- Порівняння продуктивності різних підходів
- Валідація результатів між методами
- Підтримка великих файлів через буферизацію
- Автоматичне вимірювання часу виконання

## Ключові слова для пошуку
Скрипт шукає наступні ключові слова:
- algorithm, database, network, security
- programming, python, javascript
- artificial intelligence

## Файли проекту
- `file_searcher.py` - основний Python скрипт з логікою пошуку
- `file1.txt` - тестовий файл з прикладами програмування
- `test_file.txt` - тестовий файл про веб-розробку та технології
- `README.md` - документація проекту

## Вимоги
- Python 3.x
- Стандартні бібліотеки Python (os, sys, time, concurrent.futures, multiprocessing)

## Тестові команди

### 1. Базовий тест з одним файлом
```powershell
python file_searcher.py file1.txt
```

### 2. Тест з файлом про веб-розробку
```powershell
python file_searcher.py test_file.txt
```

### 3. Тест з неіснуючим файлом (перевірка обробки помилок)
```powershell
python file_searcher.py nonexistent_file.txt
```

### 4. Запуск без аргументів (перевірка валідації)
```powershell
python file_searcher.py
```

### 5. Тест з великим файлом (якщо є)
```powershell
python file_searcher.py large_file.txt
```

## Очікувані результати

### Для file1.txt:
- Знайдені ключові слова: algorithm, database, network, security, programming, python, javascript, artificial intelligence
- Всі методи повинні давати однакові результати
- Буферизовані версії можуть бути трохи швидшими

### Для test_file.txt:
- Знайдені ключові слова: database, network, security, programming, javascript, artificial intelligence
- Файл більший, тому різниця в продуктивності буде помітніша

## Аналіз продуктивності

Скрипт автоматично вимірює та порівнює:
- Час виконання кожного методу
- Валідацію результатів між методами
- Відповідність результатів між threading та multiprocessing

## Структура коду

### Основні функції:
- `process_files()` - базова обробка файлів
- `process_files_buffered()` - обробка з буферизацією
- `search_threading()` - threading реалізація
- `search_threading_buffered()` - threading з буферизацією
- `search_multiprocessing()` - multiprocessing реалізація
- `search_multiprocessing_buffered()` - multiprocessing з буферизацією

### Параметри:
- `num_threads=4` - кількість потоків (за замовчуванням)
- `num_processes=4` - кількість процесів (за замовчуванням)
- `buffer_size=8192` - розмір буфера в байтах

## Додаткові тести

### Тест продуктивності з різними розмірами буфера:
```python
# Можна змінити в коді:
buffer_size=4096  # менший буфер
buffer_size=16384 # більший буфер
```

### Тест з різною кількістю потоків/процесів:
```python
# Можна змінити в коді:
num_threads=2     # менше потоків
num_threads=8     # більше потоків
```

## Автор
Zadorozhniak

## Ліцензія
Цей проект ліцензовано під MIT License.
