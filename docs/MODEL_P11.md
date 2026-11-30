# Samolot myśliwski PZL P.11c

## Budowa jak w samolotach z gry

Układ skopiowano z samolotów ze stałym podwoziem od Eugen: Fieseler Storch i Ju 87D (`GER/Avion.zip`). Porównano go też z polskim Hurricane'em Mk II (`POL/Avion.zip`).

| Węzeł | Typ | Rola |
|---|---|---|
| `Chassis` | siatka | kadłub, skrzydło, usterzenie stałe, podwozie, osłona silnika |
| `Bloc_Moteur_1` → `Helice_LS_1` | siatki | kołpak i dwułopatowe śmigło, oś obrotu na osi śmigła |
| `Aileron_D/G`, `Elevator_D/G`, `Rudder` | siatki | lotki, stery wysokości i kierunku, osie na zawiasach |
| `Roue_Avant`, `Roue_Arriere` | siatki | oba koła główne w jednej siatce oraz płoza ogonowa |
| `Tourelle_01` → `Axe_Canon_01` → `Canon_01` | pomocnik, pomocnik, siatka | cztery karabiny maszynowe |
| `Fx_tourelle1_tir_01…04` | pomocniki | wyloty luf: dwa w kadłubie, dwa w skrzydłach |
| `Pilot`, `FX_Vortex_D/G`, `Fx_Stress_01/02` | pomocniki | pilot, smugi z końców skrzydeł, dym przy trafieniu |

Samoloty z gry mają osobny plik `<nazwa>_train` z dwoma pomocnikami, którymi są punkty styku z ziemią. Tutaj to `P11C_train` z `Train_Avant` pod kołami i `Train_Arriere` pod płozą. Wtyczka eksportuje teraz także sceny z samymi pomocnikami.

Model jest w położeniu lotu: oś śmigła leży poziomo w `Z = 0`, a początek układu na około 30% cięciwy skrzydła, tak jak w modelach Eugen. Ziemia jest na wysokości `Z = −1,86 m`.

## Wymiary

| Element | Wartość | Pochodzenie |
|---|---:|---|
| Rozpiętość | 10,72 m | dane techniczne, skala rysunku |
| Długość | 7,41 m (dane 7,55 m) | rysunek |
| Średnica śmigła | 2,8 m | rysunek |
| Rozstaw kół | 2,42 m | rysunek z przodu |

Rysunek „PZL 11c.svg” z Wikimedia Commons (licencja CC BY-SA 3.0) zmierzono w skali 7,97 mm na piksel podglądu o wysokości 2000 px. Rysunek nie jest częścią repozytorium.

## Malowanie

Wrzesień 1939: góra khaki, spód jasny niebieskoszary. Szachownica lotnicza to cztery pola z obwódką w przeciwnym kolorze (szerokość 1/5 pola); czerwone pole jest u góry od strony krawędzi natarcia albo nosa, jak przed 1993 r. Jest na obu powierzchniach każdego skrzydła (pole 0,40 m) i po obu stronach steru kierunku (pole 0,20 m). Na kadłubie P.11c jej nie miał. Do 28 listopada 2026 r. model miał błędny wzór 4 × 4 na skrzydłach i znak na kadłubie. Wielkość i dokładne położenie znaków to szacunek. Malowanie ustawia funkcja `paint_color` w `spec_p11.py`.

## Założenia i niepewności

- Skrzydło ma profil NACA o grubości 12–13% u nasady i 6% na końcu. Profil to szacunek.
- Kabina jest otwarta. Wiatrochron to trzy przezroczyste tafle w ramce (od 28 listopada 2026 r.), zrobione jak szyby pojazdów z gry, zob. [SZYBY.md](SZYBY.md). Tafle mają też stronę wewnętrzną, żeby szkło było widać z kabiny.
- Zastrzały skrzydeł (od 28 listopada 2026 r.): po dwa z każdej strony, w widoku z boku pionowe, w 241 i 335 px rysunku. Biegną od okuć na dolnych podłużnicach kadłuba (0,46 m od osi, `Z = −0,41 m`) do skrzydła tuż za załamaniem (1,64 m od osi). Golenie podwozia wychodzą z tych samych okuć: przednia prosto w dół do osi koła, tylna skosem do przodu. Wcześniej model nie miał zastrzałów, a goleń szła pionowo do skrzydła. Zastrzały są malowane khaki z każdej strony.
- Pilot (`Pilot`) siedzi 0,28 m niżej niż pierwotnie, żeby wystawały tylko głowa i ramiona. Wcześniej w grze wystawał od pasa w górę.
- Silnik Mercury ma w wersji High dziewięć uproszczonych cylindrów.
- Śmigło: płaszczyzna śmigła leży w 95 px rysunku, tuż przed pierścieniem Townenda (wcześniej w 80 px, 12 cm za daleko), a między skrzynią korbową a piastą jest obudowa reduktora. Wcześniej kołpak wisiał 26 cm przed silnikiem.
- Trójkąty High / Mid / Low: 5096 / 2228 / 880. Low jest większy niż Hurricane Low od Eugen (599).
- Model jest jednostką `P11C_POL` (niżej); w podglądzie talii sprawdzony 28 listopada 2026 r. Rozpiętość Hurricane'a od Eugen jest około 6% większa od rzeczywistej, więc skala samolotów może być w grze nieco inna niż pojazdów.

## Budowanie

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$env:TK_SPEC = 'spec_p11'
$out = 'build\p11'
& $blender --background --factory-startup --python scripts\build_p11.py -- $out
& $blender --background --factory-startup --python scripts\texture_tk.py -- $out
& $blender --background --factory-startup --python scripts\finalize_tk.py -- $out
```

Plik `P11C_train.blend` eksportuje się wtyczką osobno, tak jak wersje Mid i Low.

## Jednostka w grze (26 listopada 2026 r.)

Wpis `P11C_POL` w `data/units.toml`. Dane jednostki, broń i wygląd w locie są skopiowane z polskiego **Hurricane’a** z gry (`Hurricane_POL`), bo ma ten sam układ węzłów co model P11C.

| Co | Jak |
|---|---|
| Broń | 4 × km wz. 33 kal. 7,92 mm: kopia lotniczych Browningów .303 ×4 z gry (`Ammo_km_wz33_x4_AirAir` / `_AirSol`), z ich efektami i dźwiękiem. Część P.11c miała tylko dwa km w kadłubie. |
| Zapas | 700 nabojów (20 serii po 35), jak Seafire z 4 × .303. **Do sprawdzenia w źródłach.** |
| Prędkość | 720 w jednostkach gry, 470 w walce (Hurricane: 1000 / 650 przy ok. 540 km/h). P.11c: ok. 390 km/h. |
| Pancerz | przód `Avion_Lourd`, reszta `Avion` (Hurricane: `Avion_Ultra_Lourd` / `Avion_Lourd`) |
| Wytrzymałość | 6 (Hurricane 7) |
| Cena | 60 (Hurricane 110) |
| Wygląd w locie | śmigło dwułopatowe o promieniu 284 jednostek, polski pilot |
| Podwozie | stałe, w głównym modelu. `P11C_train` (punkty `Train_Avant` i `Train_Arriere`, jak Storch z gry) ustawia samolot na ziemi w podglądzie. Bez tego pliku samolot w podglądzie leżał na kadłubie bez kół. |
| Paczka | zakładka lotnictwa, od fazy A, doświadczenie 1, 3 karty po jednym samolocie |

Model trafia do `Assets\3D\Units\POL\Avion\P11C` razem z `P11C_train`.

Generowanie moda z P.11c przechodzi bez błędów. W grze jednostka nie była jeszcze sprawdzana.
