# Ckm wz. 30

Podstawowy ciężki karabin maszynowy Wojska Polskiego w 1939 r.: polskie rozwinięcie chłodzonego wodą Browninga M1917, produkowane w Fabryce Karabinów w Warszawie od 1931 r. (ponad 10 000 sztuk).

| Dane | Wartość |
|---|---|
| Nabój | 7,9 × 57 mm Mauser |
| Taśma | parciana na 330 nabojów |
| Długość / lufa | 1200 mm / 720 mm |
| Masa | 13,6 kg, z wodą 16,6 kg; podstawa wz. 34: 23,3 kg |
| Szybkostrzelność | 600 strz./min teoretyczna, 400–450 praktyczna |
| Obsługa | 7 żołnierzy |

Źródło danych: polska Wikipedia, hasło „Karabin maszynowy wz. 30” (stan z 9 grudnia 2026 r.).

## Model

Źródłem jest Browning M1917 Eugen z oficjalnej paczki **Steel Division Modding Assets** (`USA/Canon.zip`, `Browning_M1917`). Skrypt `scripts/build_ckm30.py` buduje model przy każdej instalacji moda. Wynik trafia do `build/generated/CKM30` i nie wchodzi do repozytorium.

Zmiany względem M1917:

- **Lufa i chłodnica** dłuższe o 11 cm (720 mm zamiast 610 mm): rozciągnięty jest gładki środek chłodnicy.
- **Tłumik płomienia** w kształcie stożka na wylocie lufy; pomocnik błysku strzału przesunięty na jego koniec.
- **Malowanie:** chłodnica i trójnóg w khaki; komora zamkowa, mosiądz i drewno bez zmian.

Węzły, ich kolejność i osie są nietknięte, więc karabin używa animacji i pozycji obsługi M1917 z gry bez przeróbek.

| Wersja | Trójkąty |
|---|---:|
| High | 1476 |
| Mid | 606 |
| Low | 263 |

Uproszczenia:

- Trójnóg jest amerykański (M1917A1), nie polska podstawa wz. 34: do niego należą pozy obsługi i animacje.
- Kształt komory zamkowej, chwytu i celownika jest z M1917; różnic wz. 30 w tych miejscach nie odtwarzano.

## Jednostka

Wpis `CKM30_POL` w `data/units.toml`.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Vickers (`HMG_Vickers_POL`) |
| Wygląd, animacje, broń | Browning M1917 z gry (`weapon_base = HMG_M1917_Browning_US`), polska obsługa |
| Amunicja | `Ammo_ckm_wz30`: kopia `Ammo_Browning_M1917`, nazwa i kaliber polskie, 3300 nabojów (10 taśm po 330) |
| Wytrzymałość, maskowanie | 4, 4,0 |
| Prędkość, obrót | 15 km/h, ±120° |
| Cena i paczka | 20, zakładka piechoty, dwa karabiny na kartę, 3 karty, bez transportu |

W grze obsługę tworzą 4 osoby (jak we wszystkich ckm-ach gry), nie historyczne 7.
