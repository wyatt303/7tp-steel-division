# Czołg lekki Renault R35

Model pochodzi z samej Steel Division: Normandy 44, gdzie R35 jest niemieckim czołgiem zdobycznym (`GER/Char.zip`, `Char/Beutepanzer_35R` w Steel Division Modding Assets). Skrypt `scripts/build_r35.py` przemalowuje go przy każdej instalacji moda. Wynik trafia do `build/generated/R35` i nie wchodzi do repozytorium.

## Historia

Polska kupiła we Francji 100 czołgów R35; do lipca 1939 r. dotarło 50 i trafiły do 21 Batalionu Czołgów Lekkich. Większość batalionu przeszła we wrześniu do Rumunii, w walkach wzięła udział tylko część czołgów. Liczby podane z pamięci, do sprawdzenia w źródłach.

## Model

- **Znacznik gąsienic** dodaje `tag_tracks` (`game_gun.py`); do 30 listopada 2026 r. wieczorem model był eksportowany bez niego, zob. [MODEL_7TP](MODEL_7TP.md).
- **Kształt, węzły, gąsienice i animacje** bez zmian, w kolejności z oryginału (`eug_node_order`).
- **Malowanie:** niemiecki trójbarwny kamuflaż, krzyże i numery „51” zastępuje jednolity oliwkowy. Przyjęto, że czołgi zostały w fabrycznym malowaniu francuskim; odcień to szacunek, a źródeł o malowaniu polskich R35 nie sprawdzano. Rdza, wydech, gąsienice i odpryski zostają. Z bliska widać słabe ślady krawędzi dawnych plam.
- Przemalowanie rozpoznaje trzy niemieckie kolory po barwie i dla każdego osobno liczy jasność, żeby dawne plamy nie prześwitywały.

| Wersja | Trójkąty | Tekstura |
|---|---:|---:|
| High | 5907 | 2048 × 2048 |
| Mid | 2027 | 1024 × 1024 |
| Low | 614 | 256 × 256 |

## Jednostka (30 listopada 2026 r.)

Wpis `R35_POL` w `data/units.toml`, układ `vehicle` bez pola `stocks`: broń i zapas amunicji zostają jak w bazie.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Cromwell (`Cromwell_V_POL`), jak 7TP |
| Broń i wygląd w bitwie | R35 z gry (`R35_GER`) bez zmian: armata 37 mm SA 18 (przebicie 4, 51 + 51 nabojów), km Reibel (2100 nabojów) |
| Prędkość | 15 km/h, 50 km/h po drodze, jak R35 w grze |
| Pancerz | przód 5, boki i tył 4, jak R35 w grze |
| Wytrzymałość, maskowanie, optyka | 8, 1,5, 60 |
| Cena i paczka | 40, zakładka czołgów, dwa czołgi na kartę, 2 karty |

Nazwy broni w oknie jednostki są z gry („SA18L21”, „Reibel”), bo polskie R35 miały uzbrojenie fabryczne.
