# Samoloty PZL.23B Karaś i PZL.37B Łoś

## PZL.23B Karaś

Lekki bombowiec rozpoznawczy z trzyosobową załogą. Folder: `models/PZL23B`.

**Budowa jak w Ju 87D od Eugen** (jednosilnikowy bombowiec ze stałym podwoziem i tylnym strzelcem):

| Węzeł | Rola |
|---|---|
| `Chassis` | kadłub, gondola strzelca, skrzydło, usterzenie, owiewki podwozia, osłona NACA |
| `Bloc_Moteur_1` → `Helice_LS_1` | kołpak i śmigło |
| `Aileron_D/G`, `Elevator_D/G`, `Rudder` | stery |
| `Roue_Avant`, `Roue_Arriere` | koła główne w owiewkach i kółko ogonowe |
| `Tourelle_01` | stały karabin strzelający do przodu |
| `Tourelle_02`, `Tourelle_03` | karabin grzbietowy i karabin w gondoli brzusznej |
| `Pilot`, `Pilot2`, `Pilot3` | pilot, bombardier w gondoli i strzelec |
| `AS_1_1`, `AS_1_2`, `AS_2_1`, `AS_2_2` | zaczepy bomb pod skrzydłami |
| `PZL23B_train` | pomocniki `Train_Avant` i `Train_Arriere` |

**Wymiary:** rozpiętość 13,95 m, długość 9,68 m (model 9,47 m). Bryłę zmierzono na rysunku w trzech rzutach „PZL P.23B Karas.svg” z Wikimedia Commons (licencja CC BY-SA 3.0) w skali 9,33 mm na piksel.

## PZL.37B Łoś

Średni bombowiec dwusilnikowy z czteroosobową załogą. Folder: `models/PZL37B`.

**Budowa jak w Ju 88 i Ju 188 od Eugen** (dwusilnikowe bombowce z chowanym podwoziem):

| Węzeł | Rola |
|---|---|
| `Chassis` | kadłub, skrzydło, gondole silników, usterzenie z dwoma statecznikami, kabina |
| `Bloc_Moteur_1` → `Helice_LS_1` | lewy silnik (strona +Y w grze) |
| `Bloc_Moteur_2` → `Helice_LS_2` | prawy silnik |
| `Aileron_D/G`, `Elevator_D/G` | lotki i stery wysokości |
| `Rudder` | oba stery kierunku w jednej siatce, bo Ju 88 ma jeden węzeł `Rudder` |
| `Tourelle_01`, `Tourelle_02`, `Tourelle_03` | karabin w nosie, na grzbiecie i pod kadłubem |
| `Pilot`, `Pilot2`, `Pilot3` | pilot, nawigator w nosie i strzelec |
| `AS_1_1` … `AS_2_2` | bomby w kadłubie i w komorach centropłata |
| `PZL37B_train` | siatki `Train` (goleni), `Roue_Avant` (podwójne koła główne) i `Roue_Arriere` (kółko ogonowe) oraz pomocniki `Train_Avant` i `Train_Arriere` |

Model główny nie ma kół, bo podwozie jest chowane. Gra pokazuje je z pliku `_train`, tak jak w Ju 88. Plik `_train` ma własną teksturę.

**Wymiary:** rozpiętość 17,93 m, długość 12,92 m (model 13,35 m z lufą karabinu w nosie), wysokość 5,08 m.

**Pochodzenie kształtu:** na Wikimedia Commons nie ma pełnego rysunku Łosia w trzech rzutach. Proporcje odczytano z małego, 500-pikselowego podglądu rysunku „PZL P.37B Los B” na the-blueprints.com, oglądanego w przeglądarce. Dodatkowo użyto widoku bocznego i przekrojów z „Modelarza” (Wikimedia Commons, CC BY-SA 3.0) oraz zdjęć. Główne wymiary pochodzą z danych, a zarys kadłuba, gondoli i usterzenia jest przybliżony. Dokładniejszy rysunek pozwoliłby go poprawić.

## Wspólne

- Malowanie z września 1939: góra khaki, spód jasny niebieskoszary, szachownice na skrzydłach, a w Łosiu także na statecznikach. Oszklenie jest malowane ciemnym kolorem, bez osobnego materiału szyby `vitre`.
- Wtyczka w wersji 1.2.0 przyjmuje teraz pliki `_train` z siatkami podwozia i bez `Chassis`.
- Modele nie mają wpisów jednostek i w grze nie były sprawdzane.

## Budowanie

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$env:TK_SPEC = 'spec_karas'   # albo 'spec_los'
$out = 'build\karas'          # albo 'build\los'
& $blender --background --factory-startup --python scripts\build_karas.py -- $out   # albo build_los.py
& $blender --background --factory-startup --python scripts\texture_tk.py -- $out
& $blender --background --factory-startup --python scripts\finalize_tk.py -- $out
```

## PZL.37B Łoś jako jednostka w modzie (1 grudnia 2026 r.)

Wpis `PZL37B_POL` w `data/units.toml`, układ `aircraft`.

| Co | Wartość |
|---|---|
| Dane jednostki | polski Mosquito z gry (`Mosquito_110_POL`): bombowiec z komorą bombową, bez walki powietrznej |
| Model | PZL.37B ze Steel Division 2 (`ROU/Avion/PZL_P_37_B_ROU`, rumuński), przemalowany na polski przez `scripts/build_pzl37.py`; trafia do `build/generated/PZL37B`, poza repozytorium |
| Broń i wygląd w bitwie | Ju 88 S z gry (`Ju_88_S_50`); węzły modelu są ułożone pod niego |
| Uzbrojenie | 12 bomb 50 kg w jednym nalocie (wartości bomb SD 70 z gry), karabin obronny km wz. 37 z 400 nabojami |
| Prędkość | 760 (412 km/h), w walce 495; Ju 88 S w grze 1200 |
| Wytrzymałość, pancerz | 10; przód `Avion_Lourd`, reszta `Avion` |
| Cena i paczka | 150, zakładka lotnictwa, 1 samolot na kartę, 1 karta |

- **Karabin obronny:** Ju 88 ma jeden ruchomy karabin na węźle `Tourelle_01`. Skrypt robi z niego karabin grzbietowy; karabin w nosie i brzuszny są nieruchomą częścią kadłuba i nie strzelają.
- **Strzelec grzbietowy** (`Pilot2`) jest obrócony do tyłu, w stronę karabinu (`eug_tm`, jak strzelec w PZL.43A).
- **Stery kierunku:** dwa węzły `Rudder_1` i `Rudder_2`, więc wygląd używa zestawu `DepictionOperator_Airfoil_WingsAndDoubleStabilizersAirplane`.
- **Malowanie:** khaki z wierzchu, jasny błękit od spodu, szachownice na skrzydłach (z góry i z dołu) i na zewnętrznych stronach stateczników. Rumuńskie krzyże, żółte pasy i numery są usunięte.
- **Poziomy szczegółowości:** Mid i Low to gotowe siatki z SD2 (2184 i 745 trójkątów), bo upraszczanie siatki High do tej wielkości urywało skrzydła. Mid ma własny układ tekstury, a Low jest narysowany na wspólnym arkuszu wszystkich rumuńskich samolotów (`ROU/Avion/LODs`), więc każdy poziom jest przemalowywany osobno, a tekstura Low zostaje w pełnym rozmiarze. Low nie ma karabinu; jego węzły są pustymi siatkami, bo eksporter wymaga siatek.
- **Podwozie:** siatki goleni i kół z SD2 w pliku `PZL37B_train`.
- **Współrzędne tekstury:** w paczkach SD2 współrzędna V jest zapisana na 10 bitach i wartość 1,0 wraca jako 0,0. Skrypt przesuwa takie wierzchołki z powrotem (funkcja `unwrap`), inaczej część trójkątów rozciąga się przez całą teksturę.
- **Własny model** z `models/PZL37B` (`build_los.py`) zostaje w repozytorium, ale mod go nie używa.
- **Załoga:** polski pilot i drugi członek załogi, trzeci jest brytyjski, bo gra nie ma trzeciej polskiej figurki.
- **Śmigła:** promień 325 jednostek gry (1,60 m) zamiast 350.
- W grze niesprawdzone.
