# web-security-c1-idor
C1: Broken Access Control (IDOR) demo, Flask + SQLite

Навчальний проєкт: демонстрація IDOR (Insecure Direct Object Reference) на Flask + SQLite. Частина курсу з веб-безпеки.

## Що це за вразливість

Ендпоінти `GET /notes/<id>` і `POST /notes/<id>/delete` перевіряють лише, що користувач залогінений, але не перевіряють, чи належить нотатка саме йому. Будь-який залогінений користувач може читати і видаляти чужі нотатки, змінюючи `id` в адресі.

Клас: OWASP Top 10:2025, A01 Broken Access Control.

## Структура

```
bac_lab/
├── vulnerable/app.py   # навмисно вразливий застосунок
├── fixed/app.py        # виправлена версія
├── init_db.py          # створює notes.db і тестові дані
├── exploit.py          # експлойт: логін як Олена, читання і видалення нотатки Івана
├── .gitignore
└── README.md
```

## Запуск

Команди виконуються з кореня проєкту (`bac_lab`), бо база `notes.db` відкривається за відносним шляхом.

Вразлива версія:

```
python init_db.py
python vulnerable\app.py
```

В іншому вікні:

```
python exploit.py
```

Виправлена версія: зупини сервер, потім:

```
python init_db.py
python fixed\app.py
python exploit.py
```

Не запускай обидві версії одночасно: вони використовують один порт (5000). Перед кожним `exploit.py` запускай `init_db.py`, бо експлойт видаляє нотатку 2.

## Результати

| Крок | Вразлива версія | Виправлена версія |
|---|---|---|
| Читання `/notes/2` | 200, `Секретна нотатка Івана` | 404 |
| Видалення `/notes/2/delete` | 200, `deleted` | 404 |
| Перевірка `/notes/2` | 404 | 404 |

Після виправленої версії нотатка 2 лишається в `notes.db`.

## Фікс

- `view_note`: запит повертає `owner_id`, і якщо він не збігається з `session['user_id']`, віддається 404.
- `delete_note`: `DELETE ... WHERE id = ? AND owner_id = ?`. Якщо нічого не видалено (`rowcount == 0`), віддається 404.

Перевірка доступу робиться на сервері, бо `id` в адресі контролює клієнт.

## Історія комітів

- `d6a5f4b`: C1 vulnerable app with IDOR and exploit (початкова вразлива версія)
- `518cb86`: fix: check note owner in view and delete (IDOR)
- `11a03e4`: fix: restore UTF-8 encoding in vulnerable app
- `6395e62`: restructure: vulnerable/ and fixed/ versions of C1 app

## Примітки

- `secret_key` записаний у коді навмисно, для навчання. У реальному застосунку його беруть зі змінної середовища.
- Дані для тесту створює `init_db.py`, тому після експлойту його треба запускати знову.
