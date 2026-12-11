# Changelog — gdrive-sync-safe

## [1.0.2] - 2026-12-11

### Changed

- Description: «Reason why:» e indizio d'uso «Use for:» secondo il canone (gate `skill_qa`: WARN a zero). Nessun contenuto operativo modificato.

## [1.0.1] - 2026-10-24

### Added

- Regola 4: pausare `gdrive-export-watchdog.service` durante l editing dei repo in `/var/www` (ripristina i file allo snapshot di Drive; le modifiche locali possono sparire senza errore).
