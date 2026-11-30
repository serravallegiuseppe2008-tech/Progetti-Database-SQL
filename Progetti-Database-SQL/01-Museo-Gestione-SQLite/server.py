#!/usr/bin/env python3
"""Gestione Museo: server web locale che salva davvero i record su SQLite.
Nessuna dipendenza esterna: basta Python 3.
"""
import json
import sqlite3
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from threading import Timer
from webbrowser import open as apri_browser

BASE = Path(__file__).resolve().parent
DATABASE = BASE / 'museo.db'
PAGINA = BASE / 'museo_browser.html'
TABELLE = ('Artista', 'Museo', 'Finanziatore', 'Opera', 'Finanziare')
HOST, PORT = '127.0.0.1', 8765

def conn():
    db = sqlite3.connect(DATABASE, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db

def stato():
    risultato = {'tables': {}}
    with conn() as db:
        for nome in TABELLE:
            columns = [
                dict(name=r['name'], type=r['type'], required=bool(r['notnull']), pk=r['pk'])
                for r in db.execute(f'PRAGMA table_info("{nome}")')
            ]
            foreign = [
                dict(column=r['from'], to_table=r['table'], to_col=r['to'])
                for r in db.execute(f'PRAGMA foreign_key_list("{nome}")')
            ]
            rows = [dict(r) for r in db.execute(f'SELECT * FROM "{nome}" ORDER BY rowid')]
            risultato['tables'][nome] = dict(columns=columns, foreign=foreign, rows=rows, count=len(rows))
    return risultato

class Handler(BaseHTTPRequestHandler):
    def json_response(self, code, value):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == '/api/state':
            try:
                self.json_response(200, stato())
            except sqlite3.Error as e:
                self.json_response(500, {'error': f'Errore nel database: {e}'})
            return
        if path in ('/', '/museo_browser.html'):
            html = PAGINA.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(html)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(html)
            return
        self.json_response(404, {'error': 'Pagina non trovata'})

    def do_POST(self):
        if urlparse(self.path).path != '/api/insert':
            self.json_response(404, {'error': 'Indirizzo non trovato'})
            return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size < 1 or size > 100_000:
                raise ValueError('Dati della richiesta non validi')
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError('Formato dei dati non valido')
            nome = payload.get('table')
            record = payload.get('record')
            if nome not in TABELLE or not isinstance(record, dict) or not record:
                raise ValueError('Scegli una tabella e compila i campi')
            with conn() as db:
                cols = {r['name']: r for r in db.execute(f'PRAGMA table_info("{nome}")')}
                if not set(record).issubset(cols):
                    raise ValueError('Uno o più campi non esistono in questa tabella')
                for col, meta in cols.items():
                    val = record.get(col)
                    if (meta['notnull'] or meta['pk']) and (val is None or val == ''):
                        raise ValueError(f'Compila il campo obbligatorio: {col}')
                names = list(record)
                quoted = ', '.join('"' + name + '"' for name in names)
                marks = ', '.join('?' for _ in names)
                cursor = db.execute(
                    f'INSERT INTO "{nome}" ({quoted}) VALUES ({marks})',
                    [record[name] for name in names]
                )
                db.commit()
                inserted = cursor.lastrowid
            self.json_response(201, {'ok': True, 'message': 'Record salvato nel database!', 'rowid': inserted})
        except sqlite3.IntegrityError as e:
            detail = str(e)
            if 'UNIQUE constraint' in detail:
                detail = 'Esiste già un record con questa chiave. Usa un codice o una partita IVA diversi.'
            elif 'FOREIGN KEY constraint' in detail:
                detail = 'Il riferimento scelto non esiste. Seleziona un artista, museo o finanziatore già presente.'
            elif 'NOT NULL constraint' in detail:
                detail = 'Devi compilare tutti i campi obbligatori.'
            self.json_response(400, {'error': detail})
        except (sqlite3.Error, ValueError, TypeError, json.JSONDecodeError) as e:
            self.json_response(400, {'error': str(e)})
        except Exception as e:
            self.json_response(500, {'error': f'Errore imprevisto: {e}'})

if __name__ == '__main__':
    print(f'\nMuseoDB pronto: http://{HOST}:{PORT}/')
    print(f'I dati vengono salvati nel file: {DATABASE}')
    print('Lascia aperta questa finestra. Per chiudere premi Ctrl+C.\n')
    try:
        with ThreadingHTTPServer((HOST, PORT), Handler) as http:
            Timer(0.6, lambda: apri_browser(f'http://{HOST}:{PORT}/')).start()
            http.serve_forever()
    except KeyboardInterrupt:
        print('\nServer arrestato.')
    except OSError:
        print(f'Non riesco ad avviare il server: la porta {PORT} potrebbe essere già occupata.')
        print('Se hai già aperto MuseoDB, prova a visitare http://127.0.0.1:8765/')
