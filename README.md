# MakeYourReservation

## Struttura del Progetto

```
MakeYourReservation/
│
├── app.py
├── requirements.txt        # Lista dipendenze
├── README.md
├── .env.example            # Variabili d'ambiente di esempio
├── .gitignore
│
├── blueprints/ 
│   ├── auth.py             # Autenticazione e login
│   ├── bookings.py         # Gestione prenotazioni
│   ├── places.py           # Gestione luoghi
│   └── __pycache__/
│
├── model/                  # Modelli e connessione al DB
│   ├── model.py            # Modelli
│   ├── connection.py       # Connessione al database
│   └── __pycache__/
│
├── templates/              # Template HTML
│   ├── base.html           # Layout base
│   ├── auth/
│   │   └── login.html
│   ├── bookings/
│   ├── places/
│   │   ├── places.html
│   │   └── places_create.html
│   ├── user/
│   │   └── profile.html
│   └── partial/
│       └── header.html   
│
├── static/                 # File statici
│   ├── css/                # CSS
│   │   ├── header.css
│   │   ├── login.css
│   │   ├── places.css
│   │   └── table.css
│   └── img/          
│
├── uploads/                # File caricati dagli utenti (ignorata da Git)
│   └── places/
│
├── instance/               # DB Locale
│   └── makeyourreservation.db
│
└── venv/                   # Virtual environment
```


## Clonazione e implementazione dell'applicativo

1. **Clonare il repository github in una directory locale**
```bash
git clone https://github.com/bianchimattia/MakeYourReservation
```

2. **Avviare il venv**
```bash
venv\Scripts\activate
```

3. **Scaricare le dipendenze:**
```bash
pip freeze > requirements.txt
```

4. **Creare un file .env nella root del progetto e copia incollare il contenuto del file .env.example, oppure:**
```bash
cp .env.example .env
```

5. **Sostituire il contenuto delle variabili con queste:**
```bash
admin@example.com
Admin$00
```

6. **Inizializzare il DB**
```bash
flask db upgrade
```

7. **Avviare l'applicativo da terminale:**
```bash
python app.py
```

8. **Accedere tramite browser**
```bash
http://127.0.0.1:5000
```
