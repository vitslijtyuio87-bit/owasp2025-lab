# Web Security OWASP Lab

Навчальний репозиторій з типових вразливостей за OWASP Top 10:2025. Для кожної категорії: навмисно вразливий застосунок, експлойт, фікс, before/after.

## Категорії

| Категорія | Статус | Папка |
|---|---|---|
| A01 Broken Access Control (IDOR) | Готово | `a01-access-control/` |
| A02 Security Misconfiguration | У роботі | `a02-misconfiguration/` |
| A03 Software Supply Chain Failures | Не почато | |
| A05 Injection (SQLi, XSS) | Не почато | |

## Як працює кожна категорія

Усередині папки категорії:
- `vulnerable/` або розділ із вразливим кодом
- `fixed/` або виправлена версія
- `exploit.py` з експлойтом
- `README.md` з описом, запуском і результатами до і після

Не запускай кілька застосунків одночасно: вони використовують порт 5000.

## Ресурси

- PortSwigger Web Security Academy (лаби до кожної категорії)
- OWASP Top 10:2025


# C2: Security Misconfiguration (A02)

Частина лабораторії OWASP 2025. Демонструє дві помилки конфігурації Flask-застосунку і їх виправлення.

## Що було вразливим

1. **Debug-режим увімкнено за замовчуванням.** `app.run(debug=True)` вмикає консоль Werkzeug і показує traceback. Консоль захищена PIN-кодом, але PIN обчислюється з даних машини, тому на локальному або слабо захищеному сервері його можна відтворити, а отже виконати довільний код.

2. **Відсутні заголовки безпеки.** Браузер без них не має захисту від clickjacking, MIME-спуфінгу і завантаження сторонніх ресурсів.

## Фікс

**Debug керується змінною середовища.** За замовчуванням він вимкнений:

```python
if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')
```

**Заголовки додаються до кожної відповіді:**

```python
@app.after_request
def add_security_headers(resp):
    resp.headers['X-Content-Type-Options'] = 'nosniff'
    resp.headers['X-Frame-Options'] = 'DENY'
    resp.headers['Content-Security-Policy'] = "default-src 'self'"
    resp.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    return resp
```

## Before / After

**Before** (коміт `25902bd`, без `after_request`): відповідь `/login` не містить заголовків безпеки. Debug при `debug=True` вмикається завжди.

**After** (коміт `f52b9c6`): відповідь містить:

| Заголовок | Значення | Що захищає | Що зламається без нього |
|---|---|---|---|
| X-Content-Type-Options | nosniff | браузер не вгадує тип файлу | можливе виконання файлу як скрипта |
| X-Frame-Options | DENY | сторінку не можна вбудувати в iframe | clickjacking |
| Content-Security-Policy | default-src 'self' | ресурси лише з власного домену | завантаження чужих скриптів і XSS-вектори |
| Referrer-Policy | strict-origin-when-cross-origin | Referer передає лише домен | повний URL, з токенами чи id, йде на сторонні сайти |

Перевірка:

```powershell
Invoke-WebRequest -Uri http://127.0.0.1:5000/login -UseBasicParsing | Select-Object -ExpandProperty Headers
```

## Запуск

```
python init_db.py
python app.py                  # debug вимкнено
$env:FLASK_DEBUG="1"; python app.py   # debug увімкнено (тільки для локальної діагностики)
```

## Статус

- [x] Debug керується через `FLASK_DEBUG`
- [x] Заголовки безпеки
