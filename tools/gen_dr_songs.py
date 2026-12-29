#!/usr/bin/env python3
"""Double Rainbow's TRACE songs (firmware/src/dr.c), written readably here -> a C header (run by tools/build.py
generate()).
  gen_dr_songs.py OUT.h
A song: a title (C escapes allowed: \\xDC is the Latin-1 U-umlaut AF_S draws), who and when (all long out of
copyright: the old melody, never a modern arrangement), a tempo (quarter notes a minute) and its notes as NAME OCTAVE
/ LENGTH in eighths ("E5/2" a quarter, "A4/6" a dotted half, "r/2" a rest). A song with shorter notes counts in a
smaller unit at a faster tempo (HUMORESQUE: 1/32; TOREADOR: 1/12 of a quarter, for its triplets). Every song is here
twice: SHORT, its opening, and LONG, more of the piece (SEQ in TRACE changes over). A LONG that begins with "+" goes
on where SHORT ends; else it is written whole. Above each song: the score LONG was taken from.
Songs of one's own stay outside the repository: DR_SONGS_EXTRA (gen_dr_lang.py extra_songs).
The order is the order on the FM-1: easy ones people know first.
Every note must lie on the FM-1's keys at OCT 0, F3 .. G5 (MIDI 53 .. 79): the build stops if not.
Stored as two bytes a note (MIDI note, 0 a rest; length in eighths). A song written mostly in flats has its notes named
with flats on the screen."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_dr_lang   # noqa: E402

LO, HI = 53, 79
LEN = 96                                                      # the longest note
SONGS = [
    # noticky.net; the whole verse, SHORT its first line
    ("KOCKA LEZE DIROU", "Czech folk song", 112,
     "C4/1 D4/1 E4/1 F4/1 G4/2 G4/2 A4/2 A4/2 G4/4 A4/2 A4/2 G4/4",
     "+ F4/1 F4/1 F4/1 F4/1 E4/2 E4/2 D4/2 D4/2 G4/4 F4/1 F4/1 F4/1 F4/1 E4/2 E4/2 D4/2 D4/2 C4/4"),
    # klimes.mysteria.cz and prodeticokoliv.cz, the same notes; the whole verse, SHORT its first line
    ("OVCACI, CTVERACI", "Czech folk song", 100,
     "C4/2 E4/2 G4/4 C4/2 E4/2 G4/4",
     "+ E4/1 E4/1 D4/1 E4/1 F4/2 D4/2 E4/1 E4/1 D4/1 E4/1 F4/2 D4/2 E4/2 D4/2 C4/4"),
    # Wikipedia, from G to C: the middle line, and the first again
    ("ODE TO JOY", "Beethoven, 1824", 120,
     "E4/2 E4/2 F4/2 G4/2 G4/2 F4/2 E4/2 D4/2 C4/2 C4/2 D4/2 E4/2 E4/3 D4/1 D4/4 E4/2 E4/2 F4/2 G4/2 G4/2 F4/2 E4/2 "
     "D4/2 C4/2 C4/2 D4/2 E4/2 D4/3 C4/1 C4/4",
     "+ D4/2 D4/2 E4/2 C4/2 D4/2 E4/1 F4/1 E4/2 C4/2 D4/2 E4/1 F4/1 E4/2 D4/2 C4/2 D4/2 G3/2 E4/4 E4/2 F4/2 G4/2 "
     "G4/2 F4/2 E4/2 D4/2 C4/2 C4/2 D4/2 E4/2 D4/3 C4/1 C4/4"),
    # Jack Campin's Nine-Note Tunebook and musicaviva.com, the same tune in 4/4 (Wikipedia's score has these notes in
    # 3/4). The chorus and the verse
    ("LA CUCARACHA", "Mexican folk song", 144,
     "C4/1 C4/1 C4/1 F4/3 A4/1 r/1 C4/1 C4/1 C4/1 F4/3 A4/1 r/4 r/1 F4/2 F4/1 E4/1 E4/1 D4/1 D4/1 C4/4 r/1 C4/1 C4/1 "
     "C4/1 E4/3 G4/1 r/1 C4/1 C4/1 C4/1 E4/3 G4/1 r/4 r/1 C5/2 D5/1 C5/1 Bb4/1 A4/1 G4/1 F4/4",
     "+ r/4 r/1 C4/2 C4/1 F4/1 F4/1 A4/1 A4/1 C5/3 A4/3 r/2 r/1 C5/2 D5/1 C5/1 Bb4/1 A4/1 C5/1 Bb4/2 G4/2 r/4 r/1 "
     "C4/2 C4/1 E4/1 E4/1 G4/1 G4/1 Bb4/3 G4/3 r/2 r/1 C5/2 D5/1 C5/1 Bb4/1 A4/1 G4/1 F4/4"),
    # Wikipedia's score of the folk song, SHORT its first half. The slow part in the game is the game's own, so it
    # stays out
    ("KOROBEINIKI", "Folk song (the Tetris theme)", 144,
     "E4/2 B3/1 C4/1 D4/2 C4/1 B3/1 A3/2 A3/1 C4/1 E4/2 D4/1 C4/1 B3/3 C4/1 D4/2 E4/2 C4/2 A3/2 A3/4",
     "+ D4/3 F4/1 A4/2 G4/1 F4/1 E4/3 C4/1 E4/2 D4/1 C4/1 B3/2 B3/1 C4/1 D4/2 E4/2 C4/2 A3/2 A3/4"),
    # the soprano of the Kytlice choir's score of the opening chorus: its three parts, once each
    ("THE BARTERED BRIDE", "Smetana, 1866", 240,
     "G4/4 A4/4 B4/6 C5/2 B4/2 A4/2 A4/2 B4/2 A4/2 G4/2 G4/2 A4/2 B4/4 C5/4 D5/6 E5/2 D5/2 C5/2 C5/2 D5/2 C5/2 B4/2 "
     "B4/2 D5/2 G5/4 F#5/4 F#5/6 E5/2 E5/2 D5/2 D5/3 E5/1 D5/2 C5/2 C5/4 D5/4 C5/4 C5/6 B4/2 B4/2 A4/2 A4/4 E5/2 "
     "D5/2 D5/4 D5/4 C5/4 C5/6 B4/2 B4/2 A4/2 A4/3 B4/1 A4/2 G4/2 G4/4",
     "+ E5/4 E5/4 E5/4 E5/4 F5/2 E5/2 E5/2 D5/2 D5/4 D5/4 E5/4 E5/4 E5/4 E5/4 D5/2 C5/2 C5/2 B4/2 B4/4 B4/4 C5/4 "
     "C5/4 C5/4 B4/4 B4/2 A4/2 A4/2 E5/2 E5/2 D5/2 D5/4 C5/4 C5/4 C5/4 B4/4 B4/2 A4/2 A4/2 B4/2 A4/2 G4/2 G4/4"),
    # Wikimedia Commons' copy of the notes in the Czech law on state symbols, from E to C
    ("KDE DOMOV MUJ", "Skroup, 1834", 176,
     "G4/8 A4/2 G4/2 D4/4 F4/8 E4/2 D4/2 C4/8 r/4 C4/2 C4/2 C4/3 F4/1 F4/8 G4/2 A4/2 G4/2 E4/2 C4/4 r/4 C4/2 C4/2 "
     "C4/2 F4/2 F4/2 A4/2 C5/4 B4/2 A4/2 A4/4 G4/4 r/4 G4/2 G4/2 G4/10 A4/2 G4/2 F4/2 E4/8 r/4 G4/2 G4/2 B4/10 A4/2 "
     "G4/2 F4/2 E4/8",
     "+ r/4 E4/2 E4/2 E4/6 E4/2 E4/4 F#4/2 G#4/2 G#4/2 A4/2 A4/4 r/4 A4/2 A4/2 A4/2 G4/2 G4/8 F4/2 G4/2 E4/4 C5/8 "
     "B4/2 A4/2 A4/4 G4/8 D4/2 E4/2 C4/8"),
    # flutetunes.com (its first eight bars agree with Wikipedia's score), from E minor to A minor: the theme once, the
    # middle, and the theme again as the score changes it there (G sharp, here C sharp); without that return it would
    # stop on the fifth
    ("THE MOLDAU", "Smetana, 1874", 114,
     "E4/1 A4/2 B4/1 C5/2 D5/1 E5/2 E5/1 E5/3 F5/3 F5/3 E5/5 E5/1 D5/3 D5/2 D5/1 C5/2 D5/1 C5/2 C5/1 B4/3 B4/2 B4/1 "
     "A4/3",
     "+ r/2 C4/1 F4/2 G4/1 A4/2 B4/1 C5/2 D5/1 E5/2 F5/1 G5/3 D5/2 F5/1 E5/4 r/1 A3/1 D4/2 E4/1 F4/2 G4/1 A4/2 B4/1 "
     "C5/2 D5/1 E5/3 B4/2 D5/1 C5/5 C5/1 C5/3 A4/2 C5/1 E5/3 B4/2 B4/1 B4/3 A4/2 C5/1 E5/3 B4/2 B4/1 E5/3 B4/2 B4/1 "
     "E5/5 E4/1 A4/2 B4/1 C#5/2 D5/1 E5/2 E5/1 E5/3 F5/3 F5/3 E5/5 E5/1 D5/3 D5/2 D5/1 C5/2 D5/1 C5/3 B4/3 B4/2 B4/1 "
     "A4/6"),
    # flutetunes.com's flute part (the English horn's theme), from D flat to C; its bars 5 and 6 once, no closing
    # arpeggio. A violin lesson's ABC of it agrees
    ("NEW WORLD, LARGO", "Dvorak, 1893", 104,
     "E4/3 G4/1 G4/4 E4/3 D4/1 C4/4 D4/3 E4/1 G4/3 E4/1 D4/8 E4/3 G4/1 G4/4 E4/3 D4/1 C4/4 D4/2 E4/2 D4/3 C4/1 C4/8",
     "+ A4/3 C5/1 C5/4 B4/2 G4/2 A4/4 A4/2 C5/2 B4/2 G4/2 A4/8 E4/3 G4/1 G4/4 E4/3 D4/1 C4/4 D4/3 E4/1 G4/3 E4/1 "
     "D4/8 E4/3 G4/1 G4/4 C5/3 D5/1 E5/4 D5/3 C5/1 D5/2 A4/2 C5/8 D5/3 C5/1 D5/2 A4/2 C5/8 D5/6 C5/2 D5/4 A4/4 C5/16"),
    # flutetunes.com's flute part, bars 1 to 16 and 21 to 24, from G to C, its rests as written, without the grace
    # notes and trills
    ("HUMORESQUE", "Dvorak, 1894", 192,
     "C4/2 r/1 D4/1 C4/2 r/1 D4/1 E4/2 r/1 G4/1 A4/2 r/1 G4/1 C5/2 r/1 B4/1 D5/2 r/1 C5/1 B4/2 r/1 D5/1 C5/2 r/1 "
     "A4/1 G4/2 r/1 G4/1 A4/2 r/1 G4/1 C5/2 r/1 A4/1 G4/2 r/1 E4/1 D4/16 C4/2 r/1 D4/1 C4/2 r/1 D4/1 E4/2 r/1 G4/1 "
     "A4/2 r/1 G4/1 C5/2 r/1 B4/1 D5/2 r/1 C5/1 B4/2 r/1 D5/1 C5/2 r/1 A4/1 G4/2 r/1 G4/1 C5/2 r/1 C4/1 D4/4 G4/4 "
     "C4/12",
     "+ r/4 E4/4 E5/2 r/1 D5/1 D5/4 C5/4 C5/4 B4/2 r/1 A4/1 A4/4 G4/4 G4/4 F4/2 A4/2 G4/4 F4/4 E4/2 D4/2 C4/8 C4/2 "
     "D4/2 E4/4 E5/2 r/1 D5/1 D5/4 C5/4 C5/4 B4/2 r/1 A4/1 A4/4 G4/4 G4/2 F4/2 G4/2 A4/2 E4/2 D4/2 E4/2 F4/2 E4/4 "
     "Eb4/8 D4/4 C4/2 r/1 D4/1 C4/2 r/1 D4/1 E4/2 r/1 G4/1 A4/2 r/1 G4/1 C5/2 r/1 B4/1 D5/2 r/1 C5/1 B4/2 r/1 D5/1 "
     "C5/2 r/1 A4/1 G4/2 r/1 G4/1 Eb5/2 r/1 G4/1 Gb4/2 r/1 Eb5/1 D5/2 r/1 A4/1 C5/16"),
    # Mutopia (the composer's piano version): the tune twice, a fifth up twice, home, and the ending, its chords as
    # their top note an octave down, its two empty bars as one
    ("HALL OF THE MOUNTAIN KING", "Grieg, 1875", 112,
     "B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/2 F4/1 C#4/1 F4/2 E4/1 C4/1 E4/2 B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/1 "
     "B4/1 A4/1 F#4/1 D4/1 F#4/1 A4/4",
     "+ B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/2 F4/1 C#4/1 F4/2 E4/1 C4/1 E4/2 B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/1 "
     "B4/1 A4/1 F#4/1 D4/1 F#4/1 A4/4 F#4/1 G#4/1 A#4/1 B4/1 C#5/1 A#4/1 C#5/2 D5/1 A#4/1 D5/2 C#5/1 A#4/1 C#5/2 "
     "F#4/1 G#4/1 A#4/1 B4/1 C#5/1 A#4/1 C#5/2 D5/1 A#4/1 D5/2 C#5/4 F#4/1 G#4/1 A#4/1 B4/1 C#5/1 A#4/1 C#5/2 D5/1 "
     "A#4/1 D5/2 C#5/1 A#4/1 C#5/2 F#4/1 G#4/1 A#4/1 B4/1 C#5/1 A#4/1 C#5/2 D5/1 A#4/1 D5/2 C#5/4 B3/1 C#4/1 D4/1 "
     "E4/1 F#4/1 D4/1 F#4/2 F4/1 C#4/1 F4/2 E4/1 C4/1 E4/2 B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/1 B4/1 F#4/1 D4/1 "
     "F#4/1 B4/1 B3/4 r/2 B4/2 r/4 r/2 B4/2 r/4 B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/1 B4/1 A#4/1 F#4/1 A#4/1 C#5/1 "
     "B4/4 r/2 B4/2 r/4 r/2 B4/2 r/4 B3/1 C#4/1 D4/1 E4/1 F#4/1 D4/1 F#4/1 B4/1 A#4/1 F#4/1 A#4/1 C#5/1 B4/4 r/2 "
     "B4/2 r/4 r/2 B4/2 r/4 r/2 B4/2 B4/2 B4/2 B4/2 B4/2 B4/2 B4/2 r/8 r/2 B4/4"),
    # flutetunes.com's flute part, bars 1 to 16, without the grace notes; the four sixteenths in the second bar of a
    # phrase are two eighths, as in its first bar
    ("MORNING MOOD", "Grieg, 1875", 87,
     "B4/1 G#4/1 F#4/1 E4/1 F#4/1 G#4/1 B4/1 G#4/1 F#4/1 E4/1 F#4/1 G#4/1 B4/1 G#4/1 B4/1 C#5/1 G#4/1 C#5/1 B4/1 "
     "G#4/1 F#4/1 E4/2",
     "+ r/1 B4/1 G#4/1 F#4/1 E4/1 F#4/1 G#4/1 B4/1 G#4/1 F#4/1 E4/1 F#4/1 G#4/1 B4/1 G#4/1 B4/1 C#5/1 G#4/1 C#5/1 "
     "D#5/1 C5/1 A#4/1 G#4/3 D#5/1 C5/1 A#4/1 G#4/1 A#4/1 C5/1 D#5/1 C5/1 A#4/1 G#4/1 A#4/1 C5/1 D#5/1 C5/1 D#5/1 "
     "E5/1 C5/1 E5/1 D#5/1 C5/1 A#4/1 G#4/2 r/1 D#5/1 C5/1 A#4/1 G#4/1 A#4/1 C5/1 D#5/1 C5/1 A#4/1 G#4/1 A#4/1 C5/1 "
     "D#5/1 C5/1 D#5/1 E5/1 C#5/1 E5/1 F#5/1 D#5/1 C#5/1 B4/6"),
    # Wikipedia's score of Shchedryk: the sopranos' part, without its return to the beginning
    ("CAROL OF THE BELLS", "Leontovych, 1914", 150,
     "Bb4/2 A4/1 Bb4/1 G4/2 Bb4/2 A4/1 Bb4/1 G4/2 Bb4/2 A4/1 Bb4/1 G4/2 Bb4/2 A4/1 Bb4/1 G4/2 D5/2 C5/1 D5/1 Bb4/2 "
     "D5/2 C5/1 D5/1 Bb4/2 D5/2 C5/1 D5/1 Bb4/2 D5/2 C5/1 D5/1 Bb4/2 G4/6",
     "Bb4/2 A4/1 Bb4/1 G4/2 Bb4/2 A4/1 Bb4/1 G4/2 Bb4/2 A4/1 Bb4/1 G4/2 Bb4/2 A4/1 Bb4/1 G4/2 D5/2 C5/1 D5/1 Bb4/2 "
     "D5/2 C5/1 D5/1 Bb4/2 D5/2 C5/1 D5/1 Bb4/2 D5/2 C5/1 D5/1 Bb4/2 G5/2 G5/1 G5/1 F5/1 Eb5/1 D5/2 D5/1 D5/1 C5/1 "
     "Bb4/1 C5/2 C5/1 C5/1 D5/1 C5/1 G4/2 G4/1 G4/1 G4/2 D4/1 E4/1 F#4/1 G4/1 A4/1 Bb4/1 C5/1 D5/1 C5/2 Bb4/2 D4/1 "
     "E4/1 F#4/1 G4/1 A4/1 Bb4/1 C5/1 D5/1 C5/2 Bb4/2 G4/6"),
    # Mutopia (cyberhymnal.org): the chorus
    ("GREENSLEEVES", "English, 1500s", 112,
     "A4/2 C5/4 D5/2 E5/3 F5/1 E5/2 D5/4 B4/2 G4/3 A4/1 B4/2 C5/4 A4/2 A4/3 G#4/1 A4/2 B4/4 G#4/2 E4/4 A4/2 C5/4 "
     "D5/2 E5/3 F5/1 E5/2 D5/4 B4/2 G4/3 A4/1 B4/2 C5/3 B4/1 A4/2 G#4/3 F#4/1 G#4/2 A4/6",
     "+ r/6 G5/6 G5/3 F#5/1 E5/2 D5/4 B4/2 G4/3 A4/1 B4/2 C5/4 A4/2 A4/3 G#4/1 A4/2 B4/4 G#4/2 E4/4 r/2 G5/6 G5/3 "
     "F5/1 E5/2 D5/4 B4/2 G4/3 A4/1 B4/2 C5/3 B4/1 A4/2 G#4/3 F#4/1 G#4/2 A4/10"),
    # Mutopia's easy piano version of the first waltz, from C to G: the melody and the answers above it, those as
    # short as in Wikipedia's score. It ends on the keynote: the three notes after it lead into the next part. MIT
    # OpenCourseWare's MusicXML of the tune agrees from bar 17
    ("THE BLUE DANUBE", "Strauss, 1867", 168,
     "G3/2 G3/2 B3/2 D4/2 D4/4 D5/2 D5/2 r/2 B4/2 B4/2 r/2 G3/2 G3/2 B3/2 D4/2 D4/4 D5/2 D5/2 r/2 C5/2 C5/2 r/2 "
     "F#3/2 F#3/2 A3/2 E4/2 E4/4 E5/2 E5/2 r/2 C5/2 C5/2 r/2 F#3/2 F#3/2 A3/2 E4/2 E4/4 E5/2 E5/2 r/2 B4/2 B4/2",
     "+ r/2 G3/2 G3/2 B3/2 D4/2 G4/4 G5/2 G5/2 r/2 D5/2 D5/2 r/2 G3/2 G3/2 B3/2 D4/2 G4/4 G5/2 G5/2 r/2 E5/2 "
     "E5/2 r/2 A3/2 A3/2 C4/2 E4/2 E4/8 C#4/2 D4/2 B4/8 G4/2 B3/2 B3/4 A3/2 E4/4 D4/2 G3/6"),
    # flutetunes.com's flute part: the refrain, an octave down
    ("TOREADOR", "Bizet, 1875", 648,
     "C5/12 D5/9 C5/3 A4/9 r/3 A4/12 A4/9 G4/3 A4/9 Bb4/3 A4/18 r/6 Bb4/12 G4/9 C5/3 A4/18 r/6 F4/12 D4/9 G4/3 C4/18 "
     "r/6 G4/24 G4/6 D5/6 C5/6 Bb4/6 A4/6 G4/6 A4/6 Bb4/6 A4/18",
     "+ r/6 E4/12 A4/12 A4/12 Ab4/6 B4/6 E5/54 D5/2 E5/2 D5/2 Db5/6 D5/6 G4/6 A4/6 Bb4/12 r/6 A4/2 Bb4/2 A4/2 F4/6 "
     "D5/6 C5/18 r/6 r/6 F4/2 G4/2 F4/2 C4/6 Bb4/6 A4/12 G4/12 F4/24"),
    # Mutopia (first violin): the opening, an octave down, and the soft theme after it, at its own pitch
    ("EINE KLEINE NACHTMUSIK", "Mozart, 1787", 264,
     "G4/4 r/2 D4/2 G4/4 r/2 D4/2 G4/2 D4/2 G4/2 B4/2 D5/8 C5/4 r/2 A4/2 C5/4 r/2 A4/2 C5/2 A4/2 F#4/2 A4/2 D4/8",
     "+ G4/2 r/2 G4/6 B4/2 A4/2 G4/2 G4/2 F#4/2 F#4/6 A4/2 C5/2 F#4/2 A4/2 G4/2 G4/6 B4/2 A4/2 G4/2 G4/2 F#4/2 F#4/6 "
     "A4/2 C5/2 F#4/2 G4/2 G4/2 F#4/2 E4/1 F#4/1 G4/2 G4/2 A4/2 G4/1 A4/1 B4/2 B4/2 C5/2 B4/1 C5/1 D5/4 r/4 D5/8 "
     "E5/8 C5/4 C5/4 B4/4 B4/4 A4/4 A4/4 G4/2 F#4/2 E4/2 F#4/2 G4/2 r/2 A4/2 r/2 B4/2 r/2 r/4 D5/8 E5/8 D5/2 C5/2 "
     "C5/2 C5/2 C5/2 B4/2 B4/2 B4/2 B4/2 A4/2 A4/2 A4/2 G4/2 F#4/2 E4/2 F#4/2 G4/4"),
    # Mutopia: the first part, the second, and the first again
    ("TURKISH MARCH", "Mozart, 1783", 120,
     "B3/1 A3/1 G#3/1 A3/1 C4/4 D4/1 C4/1 B3/1 C4/1 E4/4 F4/1 E4/1 D#4/1 E4/1 B4/1 A4/1 G#4/1 A4/1 B4/1 A4/1 G#4/1 "
     "A4/1 C5/4 A4/2 C5/2 B4/2 A4/2 G4/2 A4/2 B4/2 A4/2 G4/2 A4/2 B4/2 A4/2 G4/2 F#4/2 E4/4",
     "+ E4/2 F4/2 G4/2 G4/2 A4/1 G4/1 F4/1 E4/1 D4/4 E4/2 F4/2 G4/2 G4/2 A4/1 G4/1 F4/1 E4/1 D4/4 C4/2 D4/2 E4/2 "
     "E4/2 F4/1 E4/1 D4/1 C4/1 B3/4 C4/2 D4/2 E4/2 E4/2 F4/1 E4/1 D4/1 C4/1 B3/4 B3/1 A3/1 G#3/1 A3/1 C4/2 r/2 D4/1 "
     "C4/1 B3/1 C4/1 E4/2 r/2 F4/1 E4/1 D#4/1 E4/1 B4/1 A4/1 G#4/1 A4/1 B4/1 A4/1 G#4/1 A4/1 C5/4 A4/2 B4/2 C5/2 "
     "B4/2 A4/2 G#4/2 A4/2 E4/2 F4/2 D4/2 C4/4 B3/4 A3/4"),
    # Mutopia (Breitkopf & Härtel, 1888): the first part, the theme's second half to end it. On the way back the left
    # hand's notes fill the right hand's rests; the pair up to E6 is an octave down
    ("F\\xDCR ELISE", "Beethoven, 1810", 66,
     "E5/1 D#5/1 E5/1 D#5/1 E5/1 B4/1 D5/1 C5/1 A4/3 C4/1 E4/1 A4/1 B4/3 E4/1 G#4/1 B4/1 C5/3 E4/1 E5/1 D#5/1 E5/1 "
     "D#5/1 E5/1 B4/1 D5/1 C5/1 A4/3 C4/1 E4/1 A4/1 B4/3 E4/1 C5/1 B4/1 A4/3",
     "+ B4/1 C5/1 D5/1 E5/3 G4/1 F5/1 E5/1 D5/3 F4/1 E5/1 D5/1 C5/3 E4/1 D5/1 C5/1 B4/3 E4/1 E5/1 E4/1 E5/1 E4/1 "
     "E5/1 D#5/1 E5/1 D#5/1 E5/1 D#5/1 E5/1 D#5/1 E5/1 D#5/1 E5/1 D#5/1 E5/1 B4/1 D5/1 C5/1 A4/3 C4/1 E4/1 A4/1 B4/3 "
     "E4/1 C5/1 B4/1 A4/4"),
    # flutetunes.com's flute part, from C to F: SHORT its first eight bars after the introduction, LONG with the
    # introduction and the second ending
    ("ENTRY OF THE GLADIATORS", "Fucik, 1897", 224,
     "F5/2 E5/2 D#5/1 E5/1 D#5/1 D5/1 C#5/2 C5/2 B4/2 C5/2 D5/2 C#5/2 C5/1 C#5/1 C5/1 B4/1 A#4/2 A4/2 G#4/2 A4/2 "
     "C5/2 G4/1 G4/1 F#4/2 G4/2 C5/2 G4/1 G4/1 F#4/2 G4/2 E4/1 F4/1 F#4/1 G4/1 G#4/1 A4/1 A#4/1 B4/1 C5/1 C#5/1 D5/1 "
     "E5/1 D5/2 C5/2",
     "A4/6 A4/1 A4/1 A4/6 A4/1 A4/1 A4/1 G#4/1 G4/1 F#4/1 F4/1 E4/1 D#4/1 D4/1 C#4/1 C4/1 B3/1 A#3/1 A3/1 G#3/1 G3/1 "
     "F#3/1 B4/6 B4/1 B4/1 B4/6 B4/1 B4/1 B4/1 A#4/1 A4/1 G#4/1 G4/1 F#4/1 F4/1 E4/1 D#4/1 D4/1 C#4/1 C4/1 B3/1 "
     "A#3/1 A3/1 G#3/1 C5/6 C5/1 C5/1 C5/6 C5/1 C5/1 C4/1 D4/1 D#4/1 E4/1 F4/1 F#4/1 G4/1 G#4/1 A4/1 A#4/1 B4/1 C5/1 "
     "C#5/1 D5/1 D#5/1 E5/1 F5/2 E5/2 D#5/1 E5/1 D#5/1 D5/1 C#5/2 C5/2 B4/2 C5/2 D5/2 C#5/2 C5/1 C#5/1 C5/1 B4/1 "
     "A#4/2 A4/2 G#4/2 A4/2 C5/2 G4/1 G4/1 F#4/2 G4/2 C5/2 G4/1 G4/1 F#4/2 G4/2 E4/1 F4/1 F#4/1 G4/1 G#4/1 A4/1 "
     "A#4/1 B4/1 C5/1 C#5/1 D5/1 E5/1 D5/2 C5/2 F5/2 E5/2 D#5/1 E5/1 D#5/1 D5/1 C#5/2 C5/2 B4/2 C5/2 D5/2 C#5/2 C5/1 "
     "C#5/1 C5/1 B4/1 A#4/2 A4/2 G#4/2 A4/2 G4/2 G4/1 G4/1 D5/2 G4/2 G#4/2 G#4/1 G#4/1 D#5/2 G#4/2 E5/1 G5/1 F#5/1 "
     "F5/1 E5/2 D5/2 C5/4"),
]
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def note(tok):
    m = re.fullmatch(r"([A-G])([#b]?)(\d)/(\d+)|r/(\d+)", tok)
    if not m:
        raise SystemExit(f"songs: {tok!r} is not NAME OCTAVE / LENGTH")
    if m[5]:
        return 0, int(m[5])
    n = 12 * (int(m[3]) + 1) + PC[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]]
    return n, int(m[4])


def tune(title, text):
    """a song's notes, checked"""
    notes = [note(t) for t in text.split()]
    played = [n for n, _ in notes if n]
    if min(played) < LO or max(played) > HI:
        raise SystemExit(f"songs: {title} reaches {min(played)} .. {max(played)}, off the keys ({LO} .. {HI})")
    if any(d < 1 or d > LEN for _, d in notes) or len(notes) > 255 or not (notes[0][0] and notes[-1][0]):
        raise SystemExit(f"songs: {title}: a length out of 1 .. {LEN}, too many notes, or a rest at an end")
    return notes


def main():
    for place, _, song in gen_dr_lang.extra_songs():
        SONGS.insert(place, song)
    if gen_dr_lang.lang():
        named = gen_dr_lang.lang().SONGS
        if len(named) != len(SONGS):
            raise SystemExit(f"songs: {len(named)} titles for {len(SONGS)} songs")
        SONGS[:] = [(*map(gen_dr_lang.c_lit, t), *s[2:]) for t, s in zip(named, SONGS)]
    out = ["/* generated by tools/gen_dr_songs.py: Double Rainbow's TRACE songs */", "#pragma once", "#include <stdint.h>",
           "typedef struct { const uint8_t *nd; uint8_t n; } dr_tune_t;",
           "typedef struct { const char *title, *who; uint16_t bpm; uint8_t flats; dr_tune_t tune[2]; } dr_song_t;   "
           "/* short, long */"]
    total = 0
    table = []
    for i, (title, who, bpm, short, long) in enumerate(SONGS):
        goes_on = long.startswith("+ ")
        whole = short + long[1:] if goes_on else long
        arrays = {f"DR_SONG_{i}": tune(title, whole)}
        n = len(tune(title, short))
        if not goes_on:                                       # (else SHORT is LONG's beginning, stored once)
            arrays[f"DR_SONG_{i}_SHORT"] = tune(title, short)
        for name, notes in arrays.items():
            out.append(f"static const uint8_t {name}[{2 * len(notes)}] = {{" + ", ".join(f"{a}, {d}" for a, d in notes) + "};")
            total += 2 * len(notes)
        total += len(title) + len(who) + 30
        flats = int(len(re.findall(r"[A-G]b", whole)) > whole.count("#"))   # the screen spells the notes the song's way
        table.append(f'    {{"{title}", "{who}", {bpm}, {flats}, {{{{{list(arrays)[-1]}, {n}}}, '
                     f'{{DR_SONG_{i}, {len(arrays[f"DR_SONG_{i}"])}}}}}}},')
    out += [f"static const dr_song_t DR_SONGS[{len(SONGS)}] = {{", *table,
            "};", f"#define DR_NSONGS {len(SONGS)}u", f"/* {total} B in all */", ""]
    Path(sys.argv[1]).write_text("\n".join(out))
    print(f"dr songs: {len(SONGS)} songs, {total} B -> {sys.argv[1]}")


if __name__ == "__main__":
    main()
