# Polling Application API

Studente: **Cristina Yinyin Hu**

## Tipo di progetto

REST API — Traccia 6: Polling Application API

## Framework

Django 5.2 + Django REST Framework 3.17
(autenticazione: dj-rest-auth + django-allauth, token DRF)

## Descrizione

API REST per creare e gestire sondaggi. Gli utenti registrati creano sondaggi con più opzioni di risposta e votano — **un solo voto per utente per sondaggio**, garantito anche da un vincolo a livello di database. Chiunque, anche senza account, può consultare la lista dei sondaggi e i risultati con i conteggi dei voti. I permessi dei ruoli sono verificati direttamente negli endpoint.

## Funzionalità per ruolo

- **Anonimo** (nessun token): lista sondaggi, dettaglio, risultati.
- **Utente autenticato** (token DRF): registrazione, login/logout, creazione sondaggi (minimo 2 opzioni), voto (1 per sondaggio), modifica/eliminazione/chiusura dei propri sondaggi.
- **Manager** (gruppo Django manager): in più può chiudere/riaprire ed eliminare qualsiasi sondaggio.
- **Admin** (superuser): accesso completo, incluso il pannello /admin/.

## Installazione locale

```bash
git clone https://github.com/cristinahyy/polling-api.git
cd polling-api
python -m venv venv
# Windows:        venv\Scripts\activate
# macOS / Linux:  source venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

L'API risponde su `http://127.0.0.1:8000/api/v1/polls/`. Il database `db.sqlite3` incluso contiene già i dati demo: non serve alcuna migrazione.

## Database

File incluso: **`db.sqlite3`** — contiene 3 sondaggi demo (uno aperto con voti, uno chiuso, uno aperto senza voti), 7 opzioni di risposta, 3 voti e 4 account demo. La fixture **`demo_data.json`** permette di ricreare tutto da un database vuoto.

Per ricreare il database da zero (opzionale):
```bash
python manage.py migrate
python manage.py loaddata demo_data.json
```

## Account demo

| username | password | ruolo |
|---|---|---|
| admin_demo | admin12345 | amministratore (superuser) |
| manager_demo | manager12345 | manager (ruolo avanzato) |
| user_demo | user12345 | utente standard (proprietario dei sondaggi 1 e 3) |
| user_demo2 | user12345 | utente standard (proprietario del sondaggio 2) |

## Deployment

**URL:** [https://polling-api-1q6r.onrender.com](https://polling-api-1q6r.onrender.com) — endpoint di prova: [/api/v1/polls/](https://polling-api-1q6r.onrender.com/api/v1/polls/)

## Endpoint

Base URL: `/api/v1`

| Metodo | URL | Auth | Ruolo | Body (esempio) | Risposta (esempio) | Descrizione                       |
|---|---|---|---|---|---|-----------------------------------|
| POST | `/dj-rest-auth/registration/` | no | pubblico | `{"username": "mario", "password1": "…", "password2": "…"}` | `201` `{"key": "<token>"}` | Registrazione (email facoltativa) |
| POST | `/dj-rest-auth/login/` | no | pubblico | `{"username": "user_demo", "password": "user12345"}` | `200` `{"key": "<token>"}` | Login: restituisce il token       |
| POST | `/dj-rest-auth/logout/` | Token | autenticato | — | `200` | Logout (invalida il token)        |
| GET | `/polls/` | no | pubblico | — | `200` lista paginata | Lista sondaggi                    |
| POST | `/polls/` | Token | autenticato | `{"question": "…", "choices": [{"text": "…"}, {"text": "…"}]}` | `201` sondaggio creato | Crea sondaggio (min 2 opzioni)    |
| GET | `/polls/<id>/` | no | pubblico | — | `200` dettaglio | Dettaglio sondaggio               |
| PUT / PATCH | `/polls/<id>/` | Token | proprietario o manager | `{"question": "…"}` | `200` aggiornato, `403` se non autorizzato | Modifica sondaggio                |
| DELETE | `/polls/<id>/` | Token | proprietario o manager | — | `204`, `403` se non autorizzato | Elimina sondaggio                 |
| POST | `/polls/<id>/vote/` | Token | autenticato | `{"choice": 1}` | `201`, `400` se doppio voto / sondaggio chiuso | Vota (1 voto per utente)          |
| GET | `/polls/<id>/results/` | no | pubblico | — | `200` `{"total_votes": 2, "choices": [{"text": "…", "votes_count": 1}, …]}` | Risultati con conteggi            |
| POST | `/polls/<id>/close/` | Token | proprietario o manager | — | `200` `{"is_closed": true}`, `403` se non autorizzato | Chiude/riapre il sondaggio        |

## Test con HTTPie

Installazione: [https://httpie.io/](https://httpie.io/) oppure `pip install httpie`.

Imposta la base URL (locale o deployata — il workflow è identico):

```bash
# bash (macOS / Linux)
BASE=http://127.0.0.1:8000/api/v1
# PowerShell (Windows)
$BASE = "http://127.0.0.1:8000/api/v1"

# per testare la versione online:
# BASE=https://polling-api-1q6r.onrender.com/api/v1
```

**1. Endpoint pubblici (anonimo: 200):**

```bash
http GET $BASE/polls/
http GET $BASE/polls/1/results/
```

**2. Login: ottieni il token:**

```bash
http POST $BASE/dj-rest-auth/login/ username=user_demo password=user12345
# {"key": "abc123..."}  ← copia questo valore e usalo al posto di <TOKEN>
```

**3. Crea un sondaggio con opzioni annidate (autenticato: 201):**

```bash
http POST $BASE/polls/ "Authorization: Token <TOKEN>" question="Pizza o sushi?" 'choices[0][text]=Pizza' 'choices[1][text]=Sushi'
```

**4. Vota (autenticato: 201):**

```bash
http POST $BASE/polls/1/vote/ "Authorization: Token <TOKEN>" choice=1
```

**5. Doppio voto: 400 con errore JSON chiaro:**

```bash
http POST $BASE/polls/1/vote/ "Authorization: Token <TOKEN>" choice=2
# {"non_field_errors": ["Hai già votato in questo sondaggio."]}
```

**6. Azione vietata: 403** (user_demo prova a modificare il sondaggio 2, che appartiene a user_demo2):

```bash
http PATCH $BASE/polls/2/ "Authorization: Token <TOKEN>" question="Hackerato!"
# 403 {"detail": "Solo il proprietario del sondaggio o un manager può eseguire questa azione."}
```

**7. Il manager può chiudere qualsiasi sondaggio (200):**

```bash
http POST $BASE/dj-rest-auth/login/ username=manager_demo password=manager12345
# usa il token del manager al posto di <MTOKEN>
http POST $BASE/polls/1/close/ "Authorization: Token <MTOKEN>"
# {"detail": "Sondaggio chiuso.", "is_closed": true}
```

**8. Anonimo che prova a creare: 401**

```bash
http POST $BASE/polls/ question="Senza login?"
# 401 {"detail": "Authentication credentials were not provided."}
```

**9. Registrazione di un nuovo utente (201):**

```bash
http POST $BASE/dj-rest-auth/registration/ username=nuovo_utente password1=prova12345XY password2=prova12345XY
```
