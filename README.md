# Double Rainbow

> **This is only a Czech translation of [Double Rainbow](https://github.com/joshbartlettband-web/Double-Rainbow).** The
> firmware, the characters and the stories are the original author's work, and this fork isn't official. It changes the
> language and the letters it needs, and adds one thing: ENV opens a guide to the arp's knobs. The translation is in the
> [`czech`](https://github.com/jozso39/double-rainbow-cz/tree/czech) branch, with a
> [guide in Czech](https://jozso39.github.io/double-rainbow-cz/). There is also an unofficial
> [manual for Melodee 0.13.1](https://jozso39.github.io/double-rainbow-cz/melodee/), the synth underneath, in English.
> The links below go to the original, in English.
>
> **Tohle je jen český překlad firmwaru [Double Rainbow](https://github.com/joshbartlettband-web/Double-Rainbow).**
> Firmware, postavy i příběhy jsou dílem původního autora. Tento neoficiální fork mění jazyk, přidává česká písmena a
> jednu novinku: tlačítko ENV otevře průvodce knoflíky arpu. Překlad je ve větvi
> [`czech`](https://github.com/jozso39/double-rainbow-cz/tree/czech) a je v ní i
> [český návod](https://jozso39.github.io/double-rainbow-cz/). K syntezátoru Melodee, který je pod tím, je
> [návod v angličtině](https://jozso39.github.io/double-rainbow-cz/melodee/). Odkazy níže vedou na anglický originál.

![Double Rainbow's startup screen](landing/screen-splash.png)

Double Rainbow is free firmware for the M-VAVE FM-1, for players about ten and up. Thirty-seven sounds have gotten out of
the Keeper's jars. Each one is a character, and each one is a real synth engine you learn by playing: Vesper runs on a
Prophet-5, Shard is FM like a DX7, Tock is an 808.

- Play it in your browser: <https://joshbartlettband-web.github.io/Double-Rainbow/webapp/try/>
- Put it on an FM-1: <https://joshbartlettband-web.github.io/Double-Rainbow/webapp/installer/> (Chrome or Edge, a
  USB cable, about a minute)
- How to play, for players and parents: <https://joshbartlettband-web.github.io/Double-Rainbow/guide/>
- Everything else: <https://joshbartlettband-web.github.io/Double-Rainbow/>

The installer backs up your FM-1 first. Using RemoteFM1 or m-flasher instead? Take the `.fwsc` from the newest
[release](https://github.com/joshbartlettband-web/Double-Rainbow/releases).

## What's in it

Every character has four knobs with names like GLOW, BITE and HOWL; hold EDIT and you see the real settings under
them. SCL opens the codex, three pages a character. Each one has its own beat and its own arp. SCRY trains your ear,
TRACE teaches 20 songs, short or long, one lit key at a time, and chords show their names and Roman numerals as you play.

Hold HOME and SAVE for 3 seconds and you're in the full Melodee firmware underneath, every engine and all.

## Where it comes from

Double Rainbow is built on [Melodee](https://github.com/keremimo/melodee) by keremimo, which is built on
[Felucca](https://github.com/hugelton/Felucca) by Leo Kuroshita (Hügelton Instruments). The engines, the sequencer,
the editor and the installer are theirs. The characters, the Keeper's codex, SCRY and TRACE are new here, and so are the CZ-1 tones and Prophet programs
the characters play (`tools/own_sounds.py`). Melodee ships Casio's CZ-1 tones and Sequential's Prophet-5 programs;
Double Rainbow leaves them out.
It's the older sibling of [Rainbow mode](https://github.com/joshbartlettband-web/felucca-rainbow), a toy I made on
Felucca for my four-year-old.

Melodee's own README is in [MELODEE.md](MELODEE.md). The plan and the notes behind every character are in
[DOUBLE-RAINBOW.md](DOUBLE-RAINBOW.md).

## Releases

GitHub builds the firmware on every push to `main`. To release a new version, change the number in `VERSION`
(1.0 to 1.1, say) and push; the build makes the GitHub release with the `.fwsc` attached. Its identity is FM-1_696 and
the version's digits, so 1.0 is FM-1_69610. Building it yourself: [BUILDING.md](BUILDING.md).

## License

GPL-3.0, like Melodee and Felucca. The package also carries three files from JieLi's AC79 SDK (Apache-2.0).
[LICENSING.md](LICENSING.md) lists every part and whose it is.
