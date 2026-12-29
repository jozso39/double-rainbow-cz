# Duha+

![Úvodní obrazovka Duhy+, STOPA s písničkou Kočka leze dírou a průvodce arpem](https://raw.githubusercontent.com/jozso39/double-rainbow-cz/czech/landing/duha.png)

Duha+ je firmware pro kapesní syntezátor M-VAVE FM-1, celý v češtině, pro hráče asi od deseti let. Vychází z
[Double Rainbow](https://github.com/joshbartlettband-web/Double-Rainbow) od Joshe a přidává české písničky, jejich
dlouhé verze a průvodce arpem. Je to neoficiální osobní projekt. *([In English](#in-english))*

Ze Strážcových sklenic uteklo 37 zvuků. Každý je postava a zároveň opravdový druh syntezátoru, na který se naučíš
hrát: Vesper běží na Prophetu-5, Střep je FM jako DX7 a Tiktak je bicí automat 808.

- **[Návod v češtině](https://jozso39.github.io/double-rainbow-cz/)**, tlačítko po tlačítku a s obrázky
- [Návod k Melodee](https://jozso39.github.io/double-rainbow-cz/melodee/), celému syntezátoru pod tím (anglicky)

## Co je tu navíc oproti Double Rainbow

- **Čeština.** Postavy, kodex, názvy efektů i hlášky. Tlačítka, nastavení arpu a jména syntezátorů zůstaly anglicky,
  aby seděly s tím, co je napsané na FM-1. Tóny se jmenují česky, tedy H a B.
- **Dvacet písniček ve STOPĚ**, seřazených od lehkých po těžké. Svítí klávesa, která je na řadě, a ty hraješ, jak
  rychle chceš. PLAY ti písničku nejdřív přehraje.
- **Krátká a dlouhá verze** každé písničky. Přepíná je tlačítko SEQ.
- **Průvodce arpem.** Tlačítko ENV vysvětlí, co dělá který knoflík arpu.
- **Tvoje jméno** zůstane na úvodní obrazovce dvě sekundy, takže se dá stihnout přečíst.

| Odkud | Písničky ve STOPĚ |
| --- | --- |
| České lidové | Kočka leze dírou · Ovčáci, čtveráci |
| Smetana | Vltava · Proč bychom se netěšili |
| Dvořák | Largo z Novosvětské · Humoreska |
| Škroup a Fučík | Kde domov můj · Vjezd gladiátorů |
| Ze světa | La Cucaracha · Korobejniki (hudba z Tetrisu) · Greensleeves · Carol of the Bells |
| Klasika | Óda na radost · Pro Elišku · Malá noční hudba · Turecký pochod · Jitro · Ve sluji krále hor · Na krásném modrém Dunaji · Toreador |

## Jak ji dostat do FM-1

Webový instalátor Double Rainbow nahraje anglický originál, Duha+ v něm není. Tu nahraješ z počítače:

1. Jestli máš na FM-1 něco vlastního, nejdřív si to zazálohuj. Skript v kroku 4 zálohu nedělá.
2. Otevři [poslední zelený běh](https://github.com/jozso39/double-rainbow-cz/actions/workflows/czech.yml), stáhni si
   dole `firmware-cs` a rozbal ho. GitHub k tomu chce přihlášení a staré soubory časem maže.
3. Stáhni si tenhle repozitář (větev `czech`) a nainstaluj, co skript potřebuje: `pip install mido python-rtmidi`.
4. Připoj FM-1 přes USB a spusť `python3 tools/fm1_install.py cesta/k/duha-plus-1.3.fwsc`. Během zápisu kabel
   neodpojuj.

Jak si firmware sestavit, popisuje [BUILDING.md](BUILDING.md). Duhu+ sestaví `DR_LANG=cs ./build.sh`, bez `DR_LANG`
vznikne anglická verze.

## Kde co je

Duha+ je ve větvi [`czech`](https://github.com/jozso39/double-rainbow-cz/tree/czech). Ve větvi `main` je kód anglického
originálu, jen s tímhle README.

| Soubor | Co v něm je |
| --- | --- |
| [tools/lang/cs.py](https://github.com/jozso39/double-rainbow-cz/blob/czech/tools/lang/cs.py) | všechny české texty |
| [tools/gen_dr_songs.py](https://github.com/jozso39/double-rainbow-cz/blob/czech/tools/gen_dr_songs.py) | písničky, čitelně po notách, a odkud jsou opsané |
| [tools/landing/navod.html](https://github.com/jozso39/double-rainbow-cz/blob/czech/tools/landing/navod.html) | text návodu |
| [DOUBLE-RAINBOW.md](DOUBLE-RAINBOW.md) | plán a poznámky k originálu (anglicky) |
| [MELODEE.md](MELODEE.md) | původní README Melodee (anglicky) |

## Odkud to je

Postavy, Strážcův kodex, VĚŠTBA, STOPA a většina kódu pocházejí z Double Rainbow. To stojí na
[Melodee](https://github.com/keremimo/melodee) od keremimo a Melodee na
[Felucca](https://github.com/hugelton/Felucca) od Lea Kuroshity (Hügelton Instruments). Odtud jsou syntezátory,
sekvencer, editor a instalátor. TKANÍ je nápad u/veecheech, VĚŠTBA a STOPA jsou nápady u/nutty_cartoon z r/MVaveFM1.

## Licence

GPL-3.0, stejně jako Double Rainbow, Melodee a Felucca. V balíčku jsou i tři soubory z JieLi AC79 SDK (Apache-2.0).
Co je čí, vypisuje [LICENSING.md](LICENSING.md).

## In English

Duha+ ("Rainbow+") is unofficial firmware for the M-VAVE FM-1, made from Josh's
[Double Rainbow](https://github.com/joshbartlettband-web/Double-Rainbow) and all in Czech. The characters, the stories
and most of the code are the original's. New here: 20 songs in TRACE, 11 of them not in the original, each short or long
(SEQ switches), a guide to the arp's knobs on ENV, and a startup screen that shows your name for two seconds.

The code is in the [`czech`](https://github.com/jozso39/double-rainbow-cz/tree/czech) branch; `main` holds the English
original. If you don't read Czech, you want the [original](https://joshbartlettband-web.github.io/Double-Rainbow/), which
has a web installer and a version for your browser. The
[Melodee 0.13.1 manual](https://jozso39.github.io/double-rainbow-cz/melodee/) here is in English and works for both.
