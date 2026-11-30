-- MUSEO.DB | 20 nuove istanze per ciascuna delle 5 tabelle (100 record)
-- Dati aggiunti a scopo didattico: nomi, opere e finanziamenti di esempio.
-- Le chiavi sono scelte per non toccare le istanze gia presenti nel DB allegato.
-- INSERT OR IGNORE consente di rilanciare lo script senza duplicare gli stessi record.
-- Eseguire su una copia oppure sul file esistente dopo backup.
PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- 1) ARTISTA: 20 nuove istanze
INSERT OR IGNORE INTO "Artista" ("cod_artista", "nome", "nazione", "data_nascita") VALUES
  (11, 'Alessandro Moretti', 'Italia', '1972-05-12'),
  (12, 'Sofia Conti', 'Italia', '1980-09-21'),
  (13, 'Lucas Ferreira', 'Brasile', '1968-11-04'),
  (14, 'Elena Ricci', 'Italia', '1991-03-17'),
  (15, 'Marta De Luca', 'Italia', '1975-12-08'),
  (16, 'Daniel Weber', 'Germania', '1983-07-19'),
  (17, 'Claire Dubois', 'Francia', '1979-06-25'),
  (18, 'Marco Bellini', 'Italia', '1964-02-14'),
  (19, 'Isabel Romero', 'Spagna', '1987-04-05'),
  (20, 'Andrea Costa', 'Italia', '1992-10-28'),
  (21, 'Nora Jensen', 'Danimarca', '1970-08-11'),
  (22, 'Tommaso Galli', 'Italia', '1985-01-30'),
  (23, 'Emily Carter', 'Regno Unito', '1977-11-16'),
  (24, 'Paolo Greco', 'Italia', '1969-09-09'),
  (25, 'Hana Mori', 'Giappone', '1988-05-07'),
  (26, 'Luca Ferraro', 'Italia', '1994-06-13'),
  (27, 'Anna Bianchi', 'Italia', '1982-02-02'),
  (28, 'Samuel Ortiz', 'Messico', '1973-12-22'),
  (29, 'Valentina Rosi', 'Italia', '1990-03-03'),
  (30, 'Omar Haddad', 'Marocco', '1981-08-18');

-- 2) MUSEO: 20 nuove istanze
INSERT OR IGNORE INTO "Museo" ("cod_museo", "nome", "citta", "proprietario", "via", "num_civico", "cap") VALUES
  (5, 'Museo delle Forme', 'Roma', 'Fondazione culturale (esempio)', 'Via delle Arti', '1', '00184'),
  (6, 'Galleria della Luce', 'Milano', 'Fondazione culturale (esempio)', 'Via delle Arti', '2', '20121'),
  (7, 'Museo dei Colori', 'Torino', 'Fondazione culturale (esempio)', 'Via delle Arti', '3', '10121'),
  (8, 'Museo del Tempo', 'Napoli', 'Fondazione culturale (esempio)', 'Via delle Arti', '4', '80121'),
  (9, 'Galleria Orizzonti', 'Bologna', 'Fondazione culturale (esempio)', 'Via delle Arti', '5', '40121'),
  (10, 'Museo delle Idee', 'Venezia', 'Fondazione culturale (esempio)', 'Via delle Arti', '6', '30121'),
  (11, 'Galleria del Mare', 'Genova', 'Fondazione culturale (esempio)', 'Via delle Arti', '7', '16121'),
  (12, 'Museo Contemporaneo del Sud', 'Palermo', 'Fondazione culturale (esempio)', 'Via delle Arti', '8', '90133'),
  (13, 'Museo delle Trame', 'Bari', 'Fondazione culturale (esempio)', 'Via delle Arti', '9', '70121'),
  (14, 'Galleria Primavera', 'Firenze', 'Fondazione culturale (esempio)', 'Via delle Arti', '10', '50122'),
  (15, 'Museo dell’Immaginazione', 'Verona', 'Fondazione culturale (esempio)', 'Via delle Arti', '11', '37121'),
  (16, 'Galleria degli Incontri', 'Pisa', 'Fondazione culturale (esempio)', 'Via delle Arti', '12', '56125'),
  (17, 'Museo delle Visioni', 'Catania', 'Fondazione culturale (esempio)', 'Via delle Arti', '13', '95121'),
  (18, 'Galleria del Silenzio', 'Perugia', 'Fondazione culturale (esempio)', 'Via delle Arti', '14', '06121'),
  (19, 'Museo dei Paesaggi', 'Trento', 'Fondazione culturale (esempio)', 'Via delle Arti', '15', '38122'),
  (20, 'Museo delle Connessioni', 'Trieste', 'Fondazione culturale (esempio)', 'Via delle Arti', '16', '34121'),
  (21, 'Galleria dei Racconti', 'Parma', 'Fondazione culturale (esempio)', 'Via delle Arti', '17', '43121'),
  (22, 'Museo delle Materie', 'Lecce', 'Fondazione culturale (esempio)', 'Via delle Arti', '18', '73100'),
  (23, 'Galleria dei Viaggi', 'Siena', 'Fondazione culturale (esempio)', 'Via delle Arti', '19', '53100'),
  (24, 'Museo del Mediterraneo', 'Catanzaro', 'Fondazione culturale (esempio)', 'Via delle Arti', '20', '88100');

-- 3) FINANZIATORE: 20 nuove istanze
INSERT OR IGNORE INTO "Finanziatore" ("partita_iva", "nome", "citta") VALUES
  ('90000000001', 'Fondazione Nuovi Talenti', 'Roma'),
  ('90000000002', 'Impresa Colori Uniti', 'Milano'),
  ('90000000003', 'Associazione Patrimonio Vivo', 'Torino'),
  ('90000000004', 'Gruppo Cultura Aperta', 'Napoli'),
  ('90000000005', 'Fondazione Sguardi', 'Bologna'),
  ('90000000006', 'Cooperativa Arte Futura', 'Venezia'),
  ('90000000007', 'Sponsor Belle Arti', 'Genova'),
  ('90000000008', 'Centro Sostegno Musei', 'Palermo'),
  ('90000000009', 'Fondazione Città Creative', 'Bari'),
  ('90000000010', 'Associazione Mecenati', 'Firenze'),
  ('90000000011', 'Impresa Cultura Verde', 'Verona'),
  ('90000000012', 'Gruppo Progetto Arte', 'Pisa'),
  ('90000000013', 'Fondazione Storie', 'Catania'),
  ('90000000014', 'Sostegno alle Gallerie', 'Perugia'),
  ('90000000015', 'Consorzio Museo Aperto', 'Trento'),
  ('90000000016', 'Fondazione Nuove Visioni', 'Trieste'),
  ('90000000017', 'Società Cultura & Idee', 'Parma'),
  ('90000000018', 'Associazione Arti Unite', 'Lecce'),
  ('90000000019', 'Gruppo Insieme per l’Arte', 'Siena'),
  ('90000000020', 'Fondazione Ponte Culturale', 'Catanzaro');

-- 4) OPERA: 20 nuove istanze, con chiavi esterne valide
INSERT OR IGNORE INTO "Opera" ("codice", "titolo", "anno", "cod_artista", "cod_museo") VALUES
  (105, 'Il giardino delle idee', 2000, 11, 5),
  (106, 'Luce oltre la città', 2001, 12, 6),
  (107, 'Onde di colore', 2002, 13, 7),
  (108, 'Le stagioni del tempo', 2003, 14, 8),
  (109, 'Il cielo immaginato', 2004, 15, 9),
  (110, 'Pensieri in movimento', 2005, 16, 10),
  (111, 'Il porto blu', 2006, 17, 11),
  (112, 'Tramonto sul Mediterraneo', 2007, 18, 12),
  (113, 'Fili e memorie', 2008, 19, 13),
  (114, 'Il primo giorno di primavera', 2009, 20, 14),
  (115, 'La stanza dei sogni', 2010, 21, 15),
  (116, 'Incontro al crepuscolo', 2011, 22, 16),
  (117, 'Oltre lo specchio', 2012, 23, 17),
  (118, 'Silenzio e vento', 2013, 24, 18),
  (119, 'La montagna lontana', 2014, 25, 19),
  (120, 'Reti invisibili', 2015, 26, 20),
  (121, 'Storie della piazza', 2016, 27, 21),
  (122, 'Pietra e movimento', 2017, 28, 22),
  (123, 'Una strada nel mondo', 2018, 29, 23),
  (124, 'Orizzonte d’autunno', 2019, 30, 24);

-- 5) FINANZIARE: 20 nuove associazioni tra finanziatori e musei
INSERT OR IGNORE INTO "Finanziare" ("partita_iva", "cod_museo", "importo") VALUES
  ('90000000001', 5, 10000.0),
  ('90000000002', 6, 12500.0),
  ('90000000003', 7, 15000.0),
  ('90000000004', 8, 17500.0),
  ('90000000005', 9, 20000.0),
  ('90000000006', 10, 22500.0),
  ('90000000007', 11, 25000.0),
  ('90000000008', 12, 27500.0),
  ('90000000009', 13, 30000.0),
  ('90000000010', 14, 32500.0),
  ('90000000011', 15, 35000.0),
  ('90000000012', 16, 37500.0),
  ('90000000013', 17, 40000.0),
  ('90000000014', 18, 42500.0),
  ('90000000015', 19, 45000.0),
  ('90000000016', 20, 47500.0),
  ('90000000017', 21, 50000.0),
  ('90000000018', 22, 52500.0),
  ('90000000019', 23, 55000.0),
  ('90000000020', 24, 57500.0);

COMMIT;

-- Verifica quanti record ci sono in ogni tabella:
SELECT 'Artista' AS tabella, COUNT(*) AS totale FROM Artista
UNION ALL SELECT 'Museo', COUNT(*) FROM Museo
UNION ALL SELECT 'Finanziatore', COUNT(*) FROM Finanziatore
UNION ALL SELECT 'Opera', COUNT(*) FROM Opera
UNION ALL SELECT 'Finanziare', COUNT(*) FROM Finanziare;
