# Skills

Sbírka praktických skillů pro Claude Code: čitelný kód, psaní, redakční práce, kritická kontrola právních dokumentů a řízení myšlenkové práce. Každý skill je samostatný; není vázaný na konkrétní projekt ani programovací jazyk.

## Katalog

| Skill | Kdy ho použít | Co dostaneš |
|---|---|---|
| [humanize-code](skills/humanize-code/SKILL.md) | Kód funguje, ale špatně se čte nebo udržuje. | Logický strom v README, kód odpovídající stromu, účelné komentáře, srovnání chování a výkonu a testy. |
| [author-style-rewriter](skills/author-style-rewriter/SKILL.md) | Chceš zásadně přepracovat styl prózy, beletrie nebo eseje. | Přepis podle zvoleného stylistického cíle, druhá redakční kontrola a zachovaný význam. |
| [saint-exupery](skills/saint-exupery/SKILL.md) | Text je zbytečně dlouhý, opakuje se nebo má nepřesné formulace. | Co nejúspornější úplný text, který neztratil podstatný význam, a stručný přehled změn. |
| [literary-submission-doctor](skills/literary-submission-doctor/SKILL.md) | Připravuješ rukopis, query letter, synopsi nebo podklady pro nakladatele a literární agenty. | Kritiku rizik odmítnutí, kontrolu požadavků a konkrétní plán úprav. |
| [harsh-legal-critic](skills/harsh-legal-critic/SKILL.md) | Potřebuješ přísně zkontrolovat smlouvu, stanovisko, podání nebo právní strategii před předáním. | Závažné vady a protiargumenty podle priority, konkrétní opravy a verdikt o připravenosti dokumentu. |
| [misterbox](skills/misterbox/SKILL.md) | Řešíš český nájemní spor: dluh, skončení nájmu, vyklizení nebo zadržení věcí. | Šestikrokový postup od důkazů a časové osy přes právní analýzu až k použitelnému návrhu dokumentu. |
| [cognitive-control-dispatcher](skills/cognitive-control-dispatcher/SKILL.md) | Potřebuješ vyřešit blokaci v projektu, rozhodnout, učit se nebo navázat po přerušení. | Jeden aktuální kognitivní cíl, nejdůležitější nejistotu, konkrétní další krok a úsporný záznam stavu. |

## Instalace

V Claude Code:

```text
/plugin marketplace add michalptacnik/skills
/plugin install skills@michalptacnik
```

## Použití

Stačí popsat, co chceš udělat. Popis v hlavičce každého skillu pomáhá Claude vybrat odpovídající postup. Skill můžeš zavolat také přímo:

```text
/skills:humanize-code src/main.py
/skills:saint-exupery <text nebo cesta k souboru>
/skills:harsh-legal-critic <dokument k revizi>
```

Úplné instrukce, další vstupy a výstupy najdeš v příslušném `SKILL.md`.

## Jak repozitář funguje

**Vstup:** požadavek uživatele a případné soubory či jiné oprávněně dostupné podklady.

**Výstup:** výsledek podle zvoleného skillu — nikoli samostatná aplikace. Skilly jsou deklarativní instrukce pro asistenta.

```text
SPUŠTĚNÍ SKILLU
|
+-- 1. Načti marketplace                      [.claude-plugin/marketplace.json]
|      Najdi společný plugin
|
+-- 2. Načti plugin                            [.claude-plugin/plugin.json]
|      Zpřístupni jednotlivé adresáře skills/
|
+-- 3. Vyber skill
|      IF uživatel zadal přímý příkaz?
|         ano -> použij jmenovaný skill
|         ne  -> vyber podle popisu a kontextu
|
+-- 4. Proveď postup                           [skills/<skill>/SKILL.md]
|      Urči vstupy a požadovaný výsledek
|      IF postup potřebuje podklady?
|         ano -> načti odpovídající references/
|         ne  -> pokračuj bez nich
|      Proveď kroky v pořadí skillu
|
+-- 5. Zkontroluj a předej výsledek
       Dodrž podmínky, omezení a formát daného skillu
```

**Důležitá rozhodnutí**

- Každý skill má vlastní `SKILL.md`, aby jej bylo možné používat a měnit samostatně.
- Podrobné metodiky jsou v `references/`; asistent načítá jen ty, které v daném kroku potřebuje.
- Práce s e-mailem, kalendářem, dokumenty nebo spisem předpokládá dostupné a oprávněně použitelné nástroje. Bez nich se skill přizpůsobí dostupným podkladům a přizná meze ověření.
- Právní skilly nenahrazují kontrolu advokáta. U časově citlivých předpisů, judikatury a podmínek literárních agentů je nutné ověřit aktuální původní zdroje.
- Veřejná verze `misterbox` obsahuje zobecněnou nájemní metodiku a pracovní vzory, nikoli soukromé spisy, klientské údaje nebo identifikátory interních precedentů. Položkový ledger má popsaný formát; volitelný původní kontrolní skript zde není součástí balíčku.

## Struktura souborů

```text
.
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── skills/
│   ├── author-style-rewriter/
│   ├── cognitive-control-dispatcher/
│   ├── harsh-legal-critic/
│   ├── humanize-code/
│   ├── literary-submission-doctor/
│   ├── misterbox/
│   └── saint-exupery/
└── README.md
```

Každý adresář obsahuje `SKILL.md` a podle potřeby `references/`.

## Jak přidat další skill

1. Vytvoř `skills/<nazev-skillu>/SKILL.md`.
2. Do úvodní YAML hlavičky uveď `name` (shodné s názvem adresáře) a `description` (kdy skill použít a co má dělat).
3. Delší podklady dej do `skills/<nazev-skillu>/references/` a z hlavního souboru na ně odkaž.
4. Aktualizuj katalog a zvyš `version` v `.claude-plugin/plugin.json`.
5. Ověř strukturu pluginu:

```text
claude plugin validate .
```
