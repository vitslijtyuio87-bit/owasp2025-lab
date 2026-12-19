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
