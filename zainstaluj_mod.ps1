# Instalacja moda Wrzesien1939 w Steel Division: Normandy 44 z plikow tego projektu.
#
#   zainstaluj_mod.bat                      (dwuklik albo z wiersza polecen)
#   powershell -ExecutionPolicy Bypass -File zainstaluj_mod.ps1 [-ModName Mod_Wrzesien1939] [-NoActivate] [-Yes]
#   powershell -ExecutionPolicy Bypass -File zainstaluj_mod.ps1 -OnlyStats     (albo tylko_statystyki.bat)
#
# -OnlyStats: szybka instalacja po zmianie liczb w data\units.toml (ceny, pancerz, bron, zapasy, karty
# battlegroupy). W istniejacym modzie przywraca czyste pliki danych gry, dodaje jednostki od nowa
# i generuje mod. Modele, karty i ikony zostaja z ostatniej pelnej instalacji, wiec po dodaniu nowej
# jednostki albo zmianie modelu czy grafiki potrzebna jest pelna instalacja.
#
# Kroki:
#   1. sprawdza, czy gra jest zamknieta i czy sa gra, Blender i jego Python,
#   2. jesli mod juz jest, przenosi go do build\mod_backup\<data>_<nazwa> (po potwierdzeniu),
#   3. tworzy nowy mod skryptem gry CreateNewMod.bat,
#   4. eksportuje modele z models\ nasza wtyczka (scripts\export_models.py),
#   5. dodaje jednostki i battlegroupe (scripts\create_battlegroup.py),
#   6. robi karty jednostek, ikony i obrazki broni (make_unit_cards, make_unit_icons, patch_unit_icons),
#      a potem zastepuje je wlasnymi grafikami z folderu graphic\ (apply_graphics),
#   7. generuje mod (GenerateMod.bat),
#   8. wlacza mod w Config.ini (kopia starego pliku trafia do build\mod_backup), chyba ze podasz -NoActivate.
#
# Nic nie jest pobierane z internetu. Skrypt zmienia tylko folder moda, plik Config.ini z lista
# wlaczonych modow i folder build\ w projekcie.

param(
    [string]$GameDir = 'C:\Program Files (x86)\Steam\steamapps\common\Steel Division',
    [string]$Blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe',
    [string]$ModName = 'Mod_Wrzesien1939',
    [switch]$NoActivate,
    [switch]$Yes,
    [switch]$OnlyGenerate,  # tylko wlasne grafiki z graphic i GenerateMod.bat w istniejacym modzie
    [switch]$OnlyStats      # tylko jednostki z data\units.toml i GenerateMod.bat w istniejacym modzie
)

$ErrorActionPreference = 'Stop'
$Project = $PSScriptRoot
$Mods = Join-Path $GameDir 'Mods'
$ModDir = Join-Path $Mods $ModName
$Stamp = Get-Date -Format 'yyyy-MM-dd_HHmmss'
$BackupRoot = Join-Path $Project 'build\mod_backup'
$ConfigIni = Join-Path $env:USERPROFILE 'Saved Games\EugenSystems\SteelDivision\mod\Config.ini'

function Step($text) { Write-Host ''; Write-Host "== $text" -ForegroundColor Cyan }
function Fail($text) { Write-Host "BLAD: $text" -ForegroundColor Red; exit 1 }

function Invoke-Blender([string]$Script, [string]$Done, [string[]]$Arguments) {
    $output = & $Blender --background --factory-startup --python (Join-Path $Project "scripts\$Script") -- @Arguments | Out-String
    $output -split "`r?`n" | Where-Object { $_ -match '^(EXPORTED|EXPORT_FAILED|CARD|ICON|Error|Traceback)' } | ForEach-Object { Write-Host "   $_" }
    if ($output -notmatch $Done) { Write-Host $output; Fail "$Script nie skonczyl pracy poprawnie." }
}

function Invoke-Python([string]$Script, [string]$Done, [string[]]$Arguments) {
    $output = & $Python -I (Join-Path $Project "scripts\$Script") @Arguments | Out-String
    $output -split "`r?`n" | Where-Object { $_ } | ForEach-Object { Write-Host "   $_" }
    if ($output -notmatch $Done) { Fail "$Script nie skonczyl pracy poprawnie." }
}

Step 'Sprawdzanie'
if (-not (Test-Path (Join-Path $Mods 'CreateNewMod.bat'))) { Fail "Nie znaleziono gry w $GameDir (podaj -GameDir)." }
if (-not (Test-Path $Blender)) { Fail "Nie znaleziono Blendera: $Blender (podaj -Blender)." }
$Python = Get-ChildItem (Split-Path $Blender) -Recurse -Filter python.exe -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -match '\\python\\bin\\python\.exe$' } | Select-Object -First 1 -ExpandProperty FullName
if (-not $Python) { Fail 'Nie znaleziono Pythona dolaczonego do Blendera.' }
if (Get-Process -Name 'SteelDivision' -ErrorAction SilentlyContinue) { Fail 'Gra jest uruchomiona. Zamknij ja i uruchom instalacje ponownie.' }
if (-not (Test-Path (Join-Path $Project 'portret_rowecki.png'))) {
    Write-Host '   Brak portret_rowecki.png: portret battlegroupy bedzie renderem czolgu.' -ForegroundColor Yellow
}
Write-Host "   Gra:    $GameDir"
Write-Host "   Mod:    $ModDir"
Write-Host "   Blender: $Blender"

if ($OnlyGenerate) {
    if (-not (Test-Path (Join-Path $ModDir "GenerateMod.bat"))) { Fail "Nie ma moda $ModDir. Uruchom pelna instalacje." }
    Step "Wlasne grafiki z folderu graphic (bez reinstalacji)"
    Invoke-Python "apply_graphics.py" "GRAPHICS_DONE" @($Project, $ModDir)
} elseif ($OnlyStats) {
    if (-not (Test-Path (Join-Path $ModDir "GenerateMod.bat"))) { Fail "Nie ma moda $ModDir. Uruchom pelna instalacje." }
    $icons = Join-Path $Project 'build\unit_icons'
    if (-not (Test-Path $icons)) { Fail "Nie ma ikon w $icons. Uruchom pelna instalacje." }

    Step 'Czyste pliki danych gry (modele, karty i ikony zostaja)'
    # The same files CreateNewMod.bat puts into a new mod: the loose files of Mods\ModData\GameData,
    # base.zip and the DLC archives. Our scripts only change these; what they add stays in place.
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    function Expand-Over([string]$Zip, [string]$Target) {
        $archive = [IO.Compression.ZipFile]::OpenRead($Zip)
        try {
            foreach ($entry in $archive.Entries) {
                if (-not $entry.Name) { continue }  # a folder
                $path = Join-Path $Target $entry.FullName
                New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
                [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $path, $true)
            }
            return $archive.Entries.Count
        } finally { $archive.Dispose() }
    }
    Copy-Item (Join-Path $Mods 'ModData\GameData') $ModDir -Recurse -Force
    $count = Expand-Over (Join-Path $Mods 'ModData\base.zip') $ModDir
    Get-ChildItem $Mods -Directory -Filter 'ModDataDLC_*' | ForEach-Object {
        $count += Expand-Over (Join-Path $_.FullName 'base.zip') (Join-Path $ModDir 'GameData')
    }
    Write-Host "   Przywrocono $count plikow."

    Step 'Jednostki i battlegroupa'
    Invoke-Python 'create_battlegroup.py' 'BATTLEGROUP_DONE' @($ModDir)

    Step 'Ikony jednostek i obrazki broni (z ostatniej pelnej instalacji)'
    Invoke-Python 'patch_unit_icons.py' 'ICONS_PATCHED' @($ModDir, $icons, (Join-Path $BackupRoot "${Stamp}_ikony"))

    Step 'Wlasne grafiki z folderu graphic'
    Invoke-Python 'apply_graphics.py' 'GRAPHICS_DONE' @($Project, $ModDir)
} else {

if (Test-Path $ModDir) {
    Step "Mod $ModName juz istnieje"
    $target = Join-Path $BackupRoot "${Stamp}_$ModName"
    if (-not $Yes) {
        $answer = Read-Host "Przeniesc obecny mod do $target i zainstalowac od nowa? [t/n]"
        if ($answer -notmatch '^[tTyY]') { Fail 'Przerwano, nic nie zmieniono.' }
    }
    New-Item -ItemType Directory -Force $BackupRoot | Out-Null
    & robocopy $ModDir $target /E /MOVE /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8 -or (Test-Path $ModDir)) { Fail "Nie udalo sie przeniesc starego moda (robocopy $LASTEXITCODE)." }
    Write-Host "   Stary mod jest w $target"
}

Step 'Tworzenie nowego moda (CreateNewMod.bat)'
# ".\" is needed when Windows has NoDefaultCurrentDirectoryInExePath set.
& cmd /c "cd /d `"$Mods`" && .\CreateNewMod.bat `"$ModName`"" | ForEach-Object { Write-Host "   $_" }
if (-not (Test-Path (Join-Path $ModDir 'GenerateMod.bat'))) { Fail 'CreateNewMod.bat nie utworzyl moda.' }

Step 'Modele z danych gry (piechota 1939, 7TP, Bofors 40 mm wz. 36, haubica 100 mm, armata 75 mm, mozdzierz 81 mm, ckm Maxim, R35, FT-17, Bofors 37 mm, Lazik, PZL.43A)'
# Built from the game's Modding Assets on every install; the result stays in build\ (game data).
Invoke-Blender 'build_pol39.py' 'POL39_DONE' @((Join-Path $Project 'build\generated\POL39'))
Invoke-Blender 'build_tp7_sd2.py' 'TP7_SD2_DONE' @((Join-Path $Project 'build\generated\TP7_JW'))
Invoke-Blender 'build_tp7dw_sd2.py' 'TP7DW_SD2_DONE' @((Join-Path $Project 'build\generated\TP7_DW'))
Invoke-Blender 'build_bofors40.py' 'BOFORS40_DONE' @((Join-Path $Project 'build\generated\B40WZ36'))
Invoke-Blender 'build_how100.py' 'HOW100_DONE' @((Join-Path $Project 'build\generated\HOW100'))
Invoke-Blender 'build_arm75.py' 'ARM75_DONE' @((Join-Path $Project 'build\generated\ARM75'))
Invoke-Blender 'build_moz81.py' 'MOZ81_DONE' @((Join-Path $Project 'build\generated\MOZ81'))
Invoke-Blender 'build_ft17.py' 'FT17_DONE' @((Join-Path $Project 'build\generated\FT17'))
Invoke-Blender 'build_maxim.py' 'MAXIM_DONE' @((Join-Path $Project 'build\generated\MAXIM'))
Invoke-Blender 'build_ckm30.py' 'CKM30_DONE' @((Join-Path $Project 'build\generated\CKM30'))
Invoke-Blender 'build_r35.py' 'R35_DONE' @((Join-Path $Project 'build\generated\R35'))
Invoke-Blender 'build_wz36_sd2.py' 'WZ36_DONE' @((Join-Path $Project 'build\generated\WZ36_BOFORS'))
Invoke-Blender 'build_lazik.py' 'LAZIK_DONE' @((Join-Path $Project 'build\generated\LAZIK'))
Invoke-Blender 'build_lazik.py' 'LAZIK_DONE' @((Join-Path $Project 'build\generated\LAZIKT'), 'transport')
# Sokol 1000 z rkm wz. 28 z Fiata 508 (potrzebuje build\generated\LAZIK z kroku wyzej).
Invoke-Blender 'build_sokol_rkm.py' 'SOKOL_RKM_DONE' @($Project, (Join-Path $Project 'build\generated\SOKOL1000'))
Invoke-Blender 'build_pzl43.py' 'PZL43_DONE' @((Join-Path $Project 'build\generated\PZL43A'))
Invoke-Blender 'build_pzl37.py' 'PZL37_DONE' @((Join-Path $Project 'build\generated\PZL37B'))

Step 'Eksport modeli wtyczka'
Invoke-Blender 'export_models.py' 'EXPORT_DONE' @($Project, $ModDir)

Step 'Jednostki i battlegroupa'
Invoke-Python 'create_battlegroup.py' 'BATTLEGROUP_DONE' @($ModDir)

Step 'Karty jednostek i grafiki battlegroupy'
Invoke-Blender 'make_unit_cards.py' 'CARDS_DONE' @($Project, (Join-Path $ModDir 'AssetsModding'))

Step 'Ikony jednostek i obrazki broni'
$icons = Join-Path $Project 'build\unit_icons'
Invoke-Blender 'make_unit_icons.py' 'ICONS_DONE' @($Project, $icons)
Invoke-Python 'patch_unit_icons.py' 'ICONS_PATCHED' @($ModDir, $icons, (Join-Path $BackupRoot "${Stamp}_ikony"))

Step 'Wlasne grafiki z folderu graphic'
Invoke-Python 'apply_graphics.py' 'GRAPHICS_DONE' @($Project, $ModDir)
}

Step 'Generowanie moda (GenerateMod.bat), to potrwa kilka minut'
# After a successful run ModGen shows a "Mod Generation Success" message box and waits for OK. Watch it:
# once it has written
# new output (the mesh pack for a full install, any file for -OnlyGenerate) and has waited idle for
# 20 s, close it, which is the same as pressing OK.
$meshPack = Join-Path $ModDir 'Gen\PC\Mesh\Pack\GfxDescriptor\Mesh_Mod.spk'
$started = Get-Date
function Test-NewOutput {
    if ($OnlyGenerate -or $OnlyStats) {
        return [bool](Get-ChildItem (Join-Path $ModDir 'Gen\PC') -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object { $_.LastWriteTime -gt $started } | Select-Object -First 1)
    }
    return (Test-Path $meshPack) -and ((Get-Item $meshPack).LastWriteTime -gt $started)
}
$log = Join-Path $env:TEMP "wrzesien1939_generatemod_$Stamp.log"
$gen = Start-Process cmd.exe -ArgumentList '/c', ".\GenerateMod.bat < NUL > `"$log`" 2>&1" -WorkingDirectory $ModDir -PassThru -WindowStyle Hidden
$null = $gen.Handle  # keeps the exit code readable after the process ends
$idle, $lastCpu, $stopped = 0, -1, $false
while (-not $gen.HasExited) {
    Start-Sleep -Seconds 5
    $modgen = Get-Process ModGen -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $modgen) { continue }
    $cpu = $modgen.CPU
    # Idle ModGen still wakes now and then; under 0.1 s of processor time in 5 s counts as idle.
    $idle = if ($lastCpu -ge 0 -and ($cpu - $lastCpu) -lt 0.1) { $idle + 5 } else { 0 }
    $lastCpu = $cpu
    if ($idle -ge 20 -and (Test-NewOutput)) {
        Write-Host '   ModGen zapisal wynik i czeka na OK w okienku "Mod Generation Success", zamykam je.' -ForegroundColor Yellow
        Stop-Process -Id $modgen.Id -Force
        $stopped = $true
    }
}
Get-Content $log -ErrorAction SilentlyContinue | Select-Object -Last 3 | ForEach-Object { Write-Host "   $_" }
if (-not $stopped -and $gen.ExitCode -ne 0) { Fail "GenerateMod.bat zakonczyl sie kodem $($gen.ExitCode). Log: $log" }
if (-not $OnlyGenerate -and -not $OnlyStats -and -not (Test-NewOutput)) { Fail "GenerateMod.bat nie zbudowal modeli moda. Log: $log" }

if ($NoActivate) {
    Step 'Mod nie zostal wlaczony (-NoActivate)'
} else {
    Step 'Wlaczanie moda w Config.ini'
    New-Item -ItemType Directory -Force (Split-Path $ConfigIni) | Out-Null
    if (Test-Path $ConfigIni) {
        Copy-Item $ConfigIni (Join-Path $BackupRoot "${Stamp}_Config.ini")
        $text = [IO.File]::ReadAllText($ConfigIni)
        if ($text -match '(?m)^ActivatedMods\s*=') {
            $text = [regex]::Replace($text, '(?m)^ActivatedMods\s*=\s*[^;\r\n]*', "ActivatedMods = $ModName|")
        } else {
            $text = $text.TrimEnd() + "`r`nActivatedMods = $ModName|`r`n"
        }
    } else {
        $text = "[Config]`r`nActivatedMods = $ModName|`r`n"
    }
    [IO.File]::WriteAllText($ConfigIni, $text)
    Write-Host "   ActivatedMods = $ModName| (inne mody zostaly wylaczone; kopia starego pliku w build\mod_backup)"
}

Step 'Gotowe'
Write-Host "   Uruchom gre. Battlegroupa: Wojsko Polskie / Wrzesien '39 (alianci)."
