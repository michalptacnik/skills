# Skills

Obecné skilly pro Claude Code. Nejsou vázané na žádný projekt ani programovací jazyk.

| Skill | Co dělá |
|---|---|
| [humanize-code](skills/humanize-code/SKILL.md) | Přepíše kód tak, aby se dal číst shora dolů. Nejdřív nakreslí logický strom do README, podle něj kód refaktoruje a okomentuje, ověří, že funguje stejně a stejně rychle, a nakonec přidá okomentované unit testy ve zvláštním pull requestu a obojí sloučí. |

## Instalace

V Claude Code:

```
/plugin marketplace add michalptacnik/skills
```

```
/plugin install skills@michalptacnik
```

## Použití

Stačí o to požádat, třeba „udělej ten kód čitelný“, nebo skill zavolat přímo:

```
/skills:humanize-code src/main.py
```

## Jak přidat další skill

1. Vytvoř složku `skills/<nazev-skillu>/` a v ní `SKILL.md`.
2. Na začátek `SKILL.md` napiš `name` (stejný jako složka) a `description`. Podle popisu Claude pozná, kdy skill použít.
3. Delší podklady dej do `skills/<nazev-skillu>/references/`.
4. Přidej řádek do tabulky nahoře a zvyš `version` v `.claude-plugin/plugin.json`.
5. Zkontroluj to příkazem `claude plugin validate .`.
