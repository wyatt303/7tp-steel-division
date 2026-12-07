@echo off
rem Szybka instalacja po zmianie liczb w data\units.toml: bez budowania modeli, kart i ikon.
rem Po dodaniu jednostki albo zmianie modelu czy grafiki uruchom zainstaluj_mod.bat.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0zainstaluj_mod.ps1" -OnlyStats %*
pause
