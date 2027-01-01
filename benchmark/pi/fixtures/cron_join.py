"""cron_join — matching giorno-settimana in semantica cron.

Semantica cron per il campo day-of-week: 0 = domenica, 1 = lunedì, …, 6 = sabato.
Usato dal pilota Pi-Pilot (task T05): contiene un bug da localizzare.
"""

from datetime import date


def parse_dow_spec(spec: str) -> set[int]:
    """'0,1,5' -> {0, 1, 5}."""
    return {int(x.strip()) for x in spec.split(",") if x.strip()}


def matches_dow(dow_spec: str, d: date) -> bool:
    """True se il giorno di `d` è incluso in `dow_spec` (semantica cron)."""
    nums = parse_dow_spec(dow_spec)
    return d.weekday() in nums
