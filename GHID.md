# AquaSCADA – Ghid tehnic

## Utilizare

Deschide Porneste.cmd pe Windows cu Python 3.13 și pip. Prima pornire după extragere necesită internet. În browser, butonul RO / EN schimbă limba fără să reseteze procesul. Exporturile păstrează schema comună și mesajele originale în română.

Vizitatorii pot consulta datele și exporturile. Pentru comenzi, alege rolul și copiază doar cheia corespunzătoare din access.local. Operatorul poate comuta modurile, modifica ținta, acționa manual echipamentele, pune pauză și confirma alarme. Admin poate și modifica reglajele PID, introduce sau elimina defecte și reseta simularea. Sesiunea expiră după 8 ore. Cheile sunt stocate în clar pentru demonstrația locală. Oricine are acces la acest fișier poate folosi ambele roluri. Pentru regenerare, oprește aplicația, mută fișierul într-un loc privat și repornește.

## Model și experiment

Rezervoarele T-01, T-02 și T-03 au 120, 100 și 150 L. La fiecare pas de aproximativ 0,25 s variația volumului este diferența debitelor de intrare și ieșire în L/s înmulțită cu durata pasului. Modelul presupune amestecare perfectă, decantare de ordinul întâi și reținere de 88% în filtru. Presiunea diferențială și temperatura sunt simulate.

1. În PID, redu ținta T-03 de la 70% la 50%. Urmărește nivelul și debitul P-02. Eroarea este ținta minus nivelul în puncte procentuale. Kp multiplică eroarea, Ki integrala în timp, iar Kd acționează cu semn negativ asupra vitezei filtrate a nivelului. Timpul este în secunde. Comanda este limitată la 0–100% din 81 L/min.
2. Selectează Praguri. La ținta de 70%, P-02 pornește la 65% și se oprește la 75%. În Manual, cererile sunt individuale, iar limitele de volum de 5% și 95% rămân active.
3. Ca Admin, activează filtrul colmatat. Când P-01 funcționează fără limitări de volum, debitul scade de la 90 la 12,6 L/min, iar presiunea diferențială crește de la 0,42 la 1,85 bar. Confirmă alarma, apoi apasă din nou butonul defectului pentru remediere. Avaria P-01 oprește transferul către T-02.

## Energie, indicatori și rapoarte

Puterea estimată în kW este 0,75 × Q1/1,5 + 0,55 × Q2/1,35 pentru debite în L/s. Puterile nominale sunt ipoteze didactice. Modelul liniar nu măsoară consumul real. Energia integrează puterea în ore. Consumul specific împarte energia la volumul livrat în m³. Timpul fără alarme este proporția duratei fără alarme active. Eroarea absolută medie folosește doar duratele în PID și Praguri, în puncte procentuale. Liniuța indică lipsa datelor necesare.

Panoul cumulează de la pornire sau resetare. SQLite salvează automat rapoarte pe intervale de circa 60 s de simulare, fără pauze. Resetarea salvează și intervalul parțial. O oprire forțată poate pierde intervalul neterminat. Descarcă rapoartele prin Rapoarte. Istoricul vizual include 120 de măsurători. CSV și Excel conțin până la 86.400 de măsurători, iar Excel include și până la 10.000 de evenimente. Resetarea păstrează istoricul. Baza history.sqlite crește fără ștergere automată.

## Comunicații pe 127.0.0.1

- HTTP și WebSocket pe 8765, flux /live la circa 2 actualizări/s.
- MQTT pe 18883, fără autentificare, JSON pe aqua/telemetry și aqua/alarms. Aplicația nu preia comenzi prin MQTT.
- Modbus TCP pe 15020, unitate 1, funcția 04, registre de intrare cu adresare de la zero. Scrierea este respinsă.

| Adresă | Valoare | Conversie |
|---|---|---|
| 0–2 | Nivel T-01 până la T-03 | ÷ 10 pentru % |
| 3 | Debit livrat | ÷ 10 pentru L/min |
| 4 | ΔP filtru | ÷ 100 pentru bar |
| 5 | Țintă T-03 | % |
| 6 | Debit relativ P-02 | ÷ 10 pentru % |
| 7 | Număr de alarme active | întreg |
| 8 | Putere estimată | W |
| 9 | Pauză | 1 pentru pauză, 0 pentru rulare |


## Oprire, mentenanță și program

Oprirea de urgență este o funcție didactică. Operator și Admin pot declanșa oprirea. Admin poate activa mentenanța. În ambele cazuri debitele simulate și puterea instantanee devin zero. Blocarea persistă după repornirea aplicației. Admin apasă Deblochează, apoi Operator sau Admin apasă Reia. Pauza obișnuită îngheață valorile afișate.

În Configurare și audit, Admin stabilește limite comune pentru rezervoare (6–34% și 81–94%) și intervalul zilnic de rulare, după ceasul laptopului. Dacă pornirea este mai târzie decât pauza, programul trece peste miezul nopții. Activarea programului aplică imediat intervalul curent. O intervenție manuală rămâne valabilă până la următoarea oră programată. Programul nu deblochează oprirea sau mentenanța.

Auditul afișează ultimele 100 de comenzi acceptate, cu ora, contul și detaliile tehnice. Conturile sunt comune, deci nu diferențiază persoanele care folosesc aceeași cheie. Scheduler indică o acțiune automată. Codurile și detaliile tehnice din audit sunt comune ambelor limbi.
