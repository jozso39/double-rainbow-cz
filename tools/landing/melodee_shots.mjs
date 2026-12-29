// SPDX-License-Identifier: GPL-3.0-only
// The Melodee manual's screenshots (landing/melodee/), from the browser build, playing what the manual tells the reader
// to play; it stops with an error where the firmware does something else than the manual says:
//   node tools/landing/melodee_shots.mjs build/emu/melodee.wasm OUT_DIR    -> OUT_DIR/*.raw (240 x 240 RGB565)
// tools/landing/make_melodee.py puts them into the page.
import fs from "fs";
const [wasm, out] = process.argv.slice(2);
const code = fs.readFileSync(wasm);
const L = ["FX", "SEL", "ENV", "LFO", "EDIT", "GLO", "HOME", "SAVE", "ARP", "SEQ", "PLAY", "REC", "OCT-", "OCT+"];
const ROLE = ["SELECT", "ALGORITHM", "PRESETS", "K1", "K2", "K3", "K4"];
const check = (ok, what) => { if (!ok) throw new Error("the manual is wrong here: " + what); };
const white = (n) => [0, 2, 4, 6, 7, 9, 11, 12, 14, 16, 18, 19, 21, 23, 24, 26][n - 1];   // the n-th white key, from F
const black = (n) => [1, 3, 5, 8, 10, 13, 15, 17, 20, 22, 25][n - 1];
let ex, mem, held = 0;

async function on(nor) {                                    // power on, with the flash of the last time
  const { instance } = await WebAssembly.instantiate(code, {});
  ex = instance.exports; mem = ex.memory; held = 0;
  ex._initialize(); ex.web_nor_erase();
  if (nor) new Uint8Array(mem.buffer, ex.web_nor(), ex.web_nor_size()).set(nor);
  ex.web_master(1023); ex.web_boot(); render(2500);
  down("HOME", "SAVE"); render(3400); up("HOME", "SAVE");   // into Melodee
  check(!ex.web_dr_on(), "HOME + SAVE held 3 s opens Melodee");
}
const flash = () => new Uint8Array(mem.buffer, ex.web_nor(), ex.web_nor_size()).slice();
const render = (ms) => { const n = Math.round(ms * 44.1); for (let k = 0; k < n; k += 128) ex.web_render(Math.min(128, n - k)); };
const bits = (b) => b.reduce((m, x) => { check(L.includes(x), x); return m | 1 << L.indexOf(x); }, 0);
const down = (...b) => { held |= bits(b); ex.web_buttons(held); render(80); };
const up = (...b) => { held &= ~bits(b); ex.web_buttons(held); render(200); };
const tap = (...b) => { for (const x of b) { down(x); up(x); } };
const turn = (r, n) => { for (let i = 0; i < Math.abs(n); i++) { ex.web_enc(ROLE.indexOf(r), Math.sign(n)); render(20); } render(200); };
const keys = (...k) => ex.web_keys(k.reduce((m, x) => m | 1 << x, 0));
const press = (k, ms = 80) => { keys(k); render(ms); keys(); render(80); };
const pixels = () => new Uint16Array(mem.buffer, ex.web_screen(), 57600).slice();
const shot = (name) => fs.writeFileSync(`${out}/${name}.raw`, Buffer.from(pixels().buffer));
const roll = () => pixels().slice(240 * 80, 240 * 200).join();   // (the notes as drawn)
const quiet = () => render(2600);                          // (the messages in the header go)
const steps = (t) => Array.from({ length: 16 }, (_, i) => ex.web_step_note(t, i));

await on();
check(!!(ex.web_bpm() === 120), "120 BPM at the start");
// ---- looking around
shot("home");
keys(7, 11, 14); render(450); shot("chord"); keys(); render(800);
const eng = [];
turn("PRESETS", 1); quiet(); shot("prophet");
for (let e = 1; e <= 8; e++) {                              // hold EDIT, a white key: the engine
  down("EDIT"); press(white(e)); render(300); quiet(); shot("no" + e);
  up("EDIT"); quiet(); eng.push(ex.web_engine(0)); keys(7, 11, 14); render(450); shot("eng" + e); keys(); render(900);
}
check(eng.join() === "19,12,2,15,3,5,11,10", "EDIT + white key picks the engine: " + eng);
await on();
// ---- a first song: the drums
turn("ALGORITHM", 3); check(ex.web_engine(3) === 10, "track 4 is the drums");
tap("SEQ"); quiet(); shot("grid0");
for (const s of [1, 5, 9, 13]) press(white(s));
press(black(2)); for (const s of [5, 13]) press(white(s));
press(black(4)); for (const s of [1, 3, 5, 7, 9, 11, 13, 15]) press(white(s));
quiet(); shot("grid"); tap("PLAY"); render(900); check(ex.web_playing(), "PLAY plays");
// .. the bass
turn("ALGORITHM", -3); tap("HOME", "SEQ", "SEQ", "SEQ", "SEQ"); quiet(); shot("phrases");
tap("OCT+"); render(200); check(steps(0).join() === "45,45,57,45,0,48,45,55,45,0,57,52,45,48,0,50", "OCT+ loads ACID: " + steps(0));
tap("SEQ"); tap("HOME"); render(1500); shot("playing");
// .. a tune over it
turn("ALGORITHM", 2); down("SEL"); press(4); turn("K2", 6); render(300); quiet(); shot("hold_sel"); up("SEL");
tap("SEL"); turn("K4", 2); quiet(); shot("scales");
tap("HOME"); down("REC"); tap("PLAY"); up("REC"); render(600); shot("rec");
const n0 = steps(2).filter(Boolean).length; check(n0 === 0, "track 3 starts empty");
for (const w of [5, 7, 8, 7, 10, 8, 7, 5, 4, 5]) press(white(w), 170);
render(1500); tap("REC"); render(300); const n1 = steps(2).filter(Boolean).length; check(n1 > 3, "REC + PLAY records the keys");
tap("SEQ", "SEQ", "SEQ", "SEQ", "SEQ"); turn("SELECT", 5); quiet(); shot("roll");      // (SEQ remembers its last page: on to NOTES)
tap("PLAY"); quiet(); const r0 = roll(); tap("EDIT"); quiet();
check(roll() !== r0, "EDIT deletes the note"); down("SAVE"); render(900); up("SAVE"); quiet(); check(roll() === r0, "SAVE held undoes it"); tap("PLAY");
// ---- effects held, the layers
tap("HOME"); down("FX"); render(900); keys(white(2)); render(400); shot("hold_fx"); keys(); render(200); up("FX");
down("GLO"); render(900); press(black(4)); render(200); shot("hold_glo"); press(black(4)); up("GLO");
down("GLO"); for (let i = 0; i < 4; i++) { press(white(8), 60); render(340); } render(100); const bpm = ex.web_bpm();
check(bpm > 120 && bpm < 130, "GLO + F taps the tempo: " + bpm); tap("OCT-"); up("GLO"); check(ex.web_bpm() === 120, "OCT- puts it back");
// ---- the project: SAVE + REC, a name, and it is there after power-off
down("SAVE"); down("REC"); up("REC"); up("SAVE"); render(600); check(!ex.web_playing(), "SAVE + REC stops first");
quiet(); shot("project"); tap("OCT+"); render(400);
press(white(9)); press(white(9)); press(white(7)); press(white(7)); render(1000); press(white(7)); press(white(4)); render(1000); shot("name");
tap("OCT+"); render(500); quiet(); shot("saved");
turn("K2", 1); quiet(); shot("boot"); const saved = [steps(0).join(), steps(2).join()], keep = flash();
tap("HOME"); turn("ALGORITHM", -2); tap("SEQ"); tap("SEQ", "SEQ", "SEQ"); turn("K1", 1); tap("OCT+"); tap("OCT+"); render(300);
const b2 = steps(0).join(); check(b2 !== saved[0], "another phrase"); down("SAVE"); down("REC"); up("REC"); up("SAVE"); render(800);
await on(flash()); check(steps(0).join() === b2, "SAVE + REC saves over the same project"); await on(keep);
// ---- patterns and the song
tap("HOME"); down("SEQ"); render(200); press(white(2)); up("SEQ"); render(300); check(!steps(2).some(Boolean), "SEQ + white key 2: an empty pattern 2");
down("SEQ"); press(white(1)); up("SEQ"); render(300); check(steps(2).some(Boolean), "SEQ + white key 1: back");
down("SEQ"); keys(white(1)); render(100); keys(white(1), white(2)); render(100); keys(); render(200); up("SEQ"); quiet();
down("SEQ"); press(white(2)); up("SEQ"); render(300); check(steps(2).join() === saved[1], "SEQ + key 1, then key 2: copied");
down("SEQ"); render(1000); up("SEQ"); quiet();
turn("K2", 0); turn("K2", 1); turn("K3", 3); turn("K1", 1); turn("K2", 1); turn("K2", 1); turn("K3", 1); quiet(); shot("song");
tap("PLAY"); render(9000); check(ex.web_playing(), "the song plays"); render(6000); check(!ex.web_playing(), "it stops after its last row");
await on(keep);
check(steps(0).join() === saved[0] && steps(2).join() === saved[1], "BOOT A brings the project back");
turn("K2", 0); const off = async () => { await on(keep); tap("SAVE", "SAVE"); turn("K2", -1); quiet(); await on(flash()); };
await off(); check(!steps(0).some(Boolean), "BOOT OFF: a new project");
tap("SAVE", "SAVE"); quiet(); turn("K1", -1); turn("K3", 1); quiet(); shot("load"); tap("OCT+"); render(600);
check(steps(0).join() === saved[0], "SAVE > PROJECT, KNOB 1 to it, KNOB 3, OCT+ loads it");
tap("SAVE"); turn("ALGORITHM", -3); turn("K1", 1); quiet(); shot("tools"); tap("OCT+"); quiet(); shot("ask"); tap("OCT+"); quiet(); tap("HOME"); quiet();
const bar = () => pixels().slice(240 * 200, 240 * 218).join(), empty = bar(); down("SAVE"); render(900); up("SAVE"); quiet(); check(bar() !== empty, "TOOLS, KNOB 1, OCT+ twice clears; SAVE held brings it back");
turn("ALGORITHM", 3); tap("SEQ"); quiet(); keys(black(9)); render(200); keys(black(9), white(5)); render(80); keys(black(9)); render(80); keys(); quiet(); shot("accent");
// ---- the arp, chords, the pages
await on();
turn("PRESETS", 5); check(ex.web_engine(0) === 19, "PRESETS"); down("SAVE"); render(900); up("SAVE"); check(ex.web_engine(0) === 0, "SAVE held brings ACID back");
turn("PRESETS", 1); tap("ARP"); turn("K1", 1); keys(7, 11, 14); render(900); shot("arp"); turn("K3", 1); render(400); keys(); tap("ARP"); turn("K3", 1); quiet(); shot("arp2");
turn("K3", -1); tap("ARP"); turn("K1", -1);
down("SEL"); turn("K2", 1); up("SEL"); tap("SEL", "SEL", "SEL"); turn("K1", 1); keys(7); render(500); shot("chordkeys"); keys(); turn("K1", -1);
await on();
turn("ALGORITHM", 2); tap("ENV"); turn("K1", 50); turn("K2", 40); turn("K3", -20); turn("K4", 60); quiet(); shot("env"); turn("ALGORITHM", -1); tap("LFO"); quiet(); shot("lfo"); tap("LFO"); quiet(); shot("lfodest");
tap("LFO"); turn("K2", 1); turn("K3", 2); turn("K4", 20); quiet(); shot("mod");
tap("FX"); quiet(); shot("fx"); tap("FX"); turn("K1", 1); quiet(); shot("slicer");
tap("GLO"); quiet(); shot("mixer"); tap("SAVE"); quiet(); shot("user"); tap("OCT+"); render(400); shot("name_sound"); tap("OCT+"); render(500);
quiet(); shot("user2");
tap("SAVE", "SAVE", "SAVE"); quiet(); shot("presets");
tap("SEQ"); tap("SEQ"); quiet(); shot("pattern"); tap("SEQ"); quiet(); shot("tempo");
down("REC"); render(900); up("REC"); quiet(); check(!ex.web_playing(), "REC held does not record"); shot("mixer2");
down("HOME"); render(900); up("HOME"); render(300); shot("menu"); turn("K1", 1); render(300); shot("menu2"); tap("OCT-");
// ---- the rest of what the manual says, without a picture
const area = (a, b) => pixels().slice(240 * a, 240 * b).join();
await on(); turn("ALGORITHM", 3); tap("SEQ"); quiet(); const g0 = area(80, 200); press(white(1)); press(white(1)); quiet(); const g1 = area(80, 200);
press(white(1)); quiet(); check(area(80, 200) !== g0, "a white key sets a step");
for (let i = 0; i < 1; i++) press(white(1)); quiet(); check(area(80, 200) === g1, "and takes it out again");
await on(); turn("ALGORITHM", 2); tap("SEL"); turn("K2", 6); turn("K3", 9); turn("K4", 2); quiet(); shot("scales_tap");
await on(); turn("ALGORITHM", 1); tap("SEQ"); quiet(); press(white(5), 150); press(white(7), 150); press(white(9), 150); quiet(); shot("written");
check(steps(1).filter(Boolean).length === 3, "keys write notes with the music stopped: " + steps(1));
tap("HOME", "SAVE", "OCT+"); render(400); tap("OCT+"); render(600); tap("HOME", "SAVE"); quiet(); shot("user_again"); turn("K1", 1); quiet(); shot("user_next");
await on(); tap("GLO", "GLO"); quiet(); shot("global"); tap("GLO"); quiet(); shot("system");
await on(); tap("ARP"); turn("K1", 5); quiet(); shot("arp_ord"); await on(); tap("EDIT"); quiet(); shot("edit1");
// (which key is which filter, by ear: zero crossings of the drums)
const bright = (k) => { keys(k); render(1200); let z = 0, n = 0, last = 0;
  for (let b = 0; b < 700; b++) { ex.web_render(128); for (const v of new Float32Array(mem.buffer, ex.web_out_l(), 128)) { if (Math.abs(v) > 1e-4) { n++; if (v * last < 0) z++; last = v; } } }
  keys(); render(600); return z / n; };
await on(keep); tap("PLAY"); render(500); down("FX"); render(900); const lo = bright(white(5)), hi = bright(white(6)); up("FX"); tap("PLAY");
check(lo * 3 < hi, `FX + C is low-pass, D high-pass: ${lo} ${hi}`);
// ---- the same with the first button held for long, as a person may
const slow = async (...b) => { await on(keep); tap("HOME"); down(...b); render(1500); };
await slow("SAVE"); tap("REC"); up("SAVE"); render(900); check(steps(0).join() === saved[0], "SAVE held long + REC, nothing loaded: nothing undone");
await on(); turn("PRESETS", 1); down("SAVE"); render(1500); tap("REC"); up("SAVE"); render(600); check(ex.web_engine(0) === 0, "SAVE held long undoes the last sound");
quiet(); tap("HOME"); down("SAVE"); render(900); up("SAVE"); check(ex.web_engine(0) === 19, "SAVE held again brings it back");
await on(keep); tap("HOME", "PLAY"); render(800); const red = () => pixels().slice(0, 240 * 30).map((c) => c >> 8 | c << 8).filter((c) => c >> 11 > 26 && (c >> 5 & 63) < 24).length;
check(!red(), "no red dot"); tap("REC"); render(300); check(ex.web_playing() && red(), "REC tapped while playing records");
await slow("SEQ"); press(white(2)); up("SEQ"); render(300); check(!steps(2).some(Boolean), "SEQ held long + white key 2");
down("SEQ"); render(1500); press(white(1)); keys(white(1)); render(900); keys(white(1), white(2)); render(300); keys(); render(200); up("SEQ"); render(300);
down("SEQ"); press(white(2)); up("SEQ"); render(300); check(steps(2).join() === saved[1], "copied, held long");
// ---- the first song's tip: a track emptied while the song plays, the others and the sounds as they were
const blocks = () => { tap("HOME"); quiet(); return pixels().slice(240 * 200, 240 * 218).map((c) => c >> 8 | c << 8).filter((c) => c >> 11 > 28 && (c >> 5 & 63) > 40 && (c & 31) < 20).length; };   // (HOME's strip of steps: the yellow)
await on(); turn("ALGORITHM", 3); check(blocks() === 0, "no beat yet"); tap("SEQ"); quiet(); for (const s of [1, 5, 9, 13]) press(white(s)); quiet(); const beat = blocks();
turn("ALGORITHM", -3); tap("HOME", "SEQ", "SEQ", "SEQ", "SEQ"); quiet(); tap("OCT+"); render(300); const bass = steps(0).join();
check(beat > 0 && steps(0).some(Boolean), "a beat to clear, a bass to keep"); tap("HOME", "PLAY"); render(900);
turn("ALGORITHM", 3); tap("SAVE", "SAVE", "SAVE"); turn("K1", 1); tap("OCT+"); render(300); tap("OCT+"); quiet();
check(blocks() === 0, "TOOLS, KNOB 1, OCT+ twice clears the drum track");
check(ex.web_playing() && ex.web_engine(3) === 10 && steps(0).join() === bass, "the music plays on, the drum sound and the bass stay");
down("SAVE"); render(900); up("SAVE"); quiet(); check(blocks() === beat, `SAVE held brings the beat back: ${blocks()} ${beat}`);
// ---- the other tips, each from power-on, and what the arp makes of a chord
// (what is heard: the strongest of the notes lo..hi, in n windows of ms)
const heard = (n, ms = 125, lo = 48, hi = 84) => Array.from({ length: n }, () => { const x = [];
  for (let b = 0; b < Math.round(ms * 44.1 / 128); b++) { ex.web_render(128); x.push(...new Float32Array(mem.buffer, ex.web_out_l(), 128)); }
  const power = (m) => { const w = 2 * Math.PI * 440 * 2 ** ((m - 69) / 12) / 44100; let c = 0, s = 0; x.forEach((v, i) => { c += v * Math.cos(w * i); s += v * Math.sin(w * i); }); return c * c + s * s; };
  let best = lo; for (let m = lo, e = -1; m <= hi; m++) { const p = power(m); if (p > e) { e = p; best = m; } } return best; });
const level = (ms) => { let e = 0, n = 0; for (let b = 0; b < ms * 44.1 / 128; b++) { ex.web_render(128); for (const v of new Float32Array(mem.buffer, ex.web_out_l(), 128)) { e += v * v; n++; } } return Math.sqrt(e / n); };
const hears = (want, what, ...a) => { const got = heard(...a).join(); check(got === want, `${what}: ${got}`); };
const [KC, KE, KF, KG, KA] = [7, 11, 12, 14, 16];           // (C4, E4, F4, G4, A4)
await on(); turn("ALGORITHM", 1); for (const p of ["MARIMBA", "ORGAN", "PLUCK"]) { turn("PRESETS", 1); quiet(); check(ex.web_engine(1) === 12, p + " is FM6"); }
await on(); turn("ALGORITHM", 3); tap("SEQ"); press(black(4)); press(white(3)); press(black(1)); for (const s of [1, 5, 13, 11]) press(white(s)); quiet(); const bounce = area(80, 200);
await on(); turn("ALGORITHM", 3); tap("SEQ"); for (const s of [1, 5, 9, 13]) press(white(s)); press(black(4)); press(white(3)); press(black(1)); press(white(9)); press(white(11)); quiet(); check(area(80, 200) === bounce, "1st black key, 9 out, 11 in");
tap("PLAY"); render(600); const full = level(500); down("FX"); keys(white(7)); render(1000); check(level(300) < full / 50, "FX + E: tape stop"); keys(); up("FX"); check(level(500) > full / 2, "and back");
// .. patterns: the drums copied, the copy without its kicks
tap("PLAY"); await on(); turn("ALGORITHM", 3); tap("SEQ"); press(black(4)); press(white(3)); press(black(1)); for (const s of [5, 9, 13, 1]) press(white(s)); quiet(); const g1st = area(80, 200);
down("SEQ"); keys(white(1)); render(100); keys(white(1), white(2)); render(100); keys(); render(100); press(white(2)); up("SEQ"); quiet(); check(area(80, 200) === g1st, "the drums copied, on the same page");
for (const s of [1, 5, 9, 13]) press(white(s)); quiet(); check(area(80, 200) !== g1st, "no kicks in 2"); tap("PLAY"); render(500); down("SEQ"); press(white(1)); up("SEQ"); render(2500); tap("PLAY"); quiet(); check(area(80, 200) === g1st, "1 has them");
// .. an octave, on NOTES
await on(); turn("ALGORITHM", 2); tap("SEQ"); quiet(); press(white(5), 150); press(white(7), 150); turn("SELECT", -1); quiet(); const o0 = steps(2); turn("K2", 12); const o1 = steps(2);
check(o1.map((v, i) => v - o0[i]).filter(Boolean).join() === "12", `KNOB 2, twelve clicks: ${o0} ${o1}`);
await on(); down("GLO"); for (let i = 0; i < 4; i++) { press(white(8), 60); render(340); } up("GLO"); tap("PLAY"); check(ex.web_bpm() > 120 && ex.web_playing(), "GLO + F four times, stopped: the tempo");
// .. two scales on the same keys, vibrato
await on(); turn("ALGORITHM", 1); tap("SEL"); turn("K4", 2); const eight = () => { let r = []; for (let k = 5; k < 13; k++) { keys(white(k)); r.push(heard(1, 150)[0]); keys(); render(1200); } return r.join(); };
turn("K2", 1); check(eight() === "60,62,64,65,67,69,71,72", "WHITE, Major"); turn("K2", 1); check(eight() === "60,62,63,65,67,68,70,72", "one more click: Natural minor");
await on(); turn("ALGORITHM", 2); tap("LFO", "LFO"); quiet(); const swing = () => { keys(KC); render(300); const h = heard(60, 40, 36, 96); keys(); render(500); return Math.max(...h) - Math.min(...h); };
check(swing() === 0, "LFO at 0"); turn("K1", 2); check(swing() <= 2, "PIT, two clicks: a little"); turn("K1", 40); check(swing() > 12, "further: a siren");
// .. the arp: three fingers on track 3; one finger with a chord on track 2, not on 1 and 3 until POLY
await on(); turn("ALGORITHM", 2); tap("ARP"); turn("K1", 1); turn("K2", 1); keys(KC, KE, KG); hears("60,64,67,60,64,67", "three fingers, 1/32", 6, 62.5); keys();
for (const t of [0, 2]) { await on(); turn("ALGORITHM", t); tap("SEL", "SEL", "SEL"); turn("K1", 1); tap("ARP"); turn("K1", 1); keys(KC); hears("60,60,60,60", "tracks 1 and 3: the root only", 4); keys(); render(300);
  tap("EDIT", "EDIT", "EDIT"); turn("K1", -2); tap("ARP"); keys(KC); hears("60,64,67,60,64,67", "VCE POLY: the chord", 6); keys(); }
const one = async (chrd, voic, want, what, set = () => {}, ...a) => { await on(); tap("HOME"); turn("ALGORITHM", 1); turn("PRESETS", 1); tap("SEL", "SEL", "SEL"); turn("K1", chrd); turn("K2", voic); tap("ARP"); turn("K1", 1); set(); if (want) { keys(KC); hears(want, what, want.split(",").length, ...a); keys(); render(500); } };
await one(2, 0, "60,64,67,71,60,64,67,71", "DIA7"); await one(2, 0, "60,64,67,71,60,64,67,71", "DIA7 on Major", () => { tap("SEL"); tap("SEL"); turn("K2", 1); }); await one(1, 1, "60,67,76,60,67,76", "OPEN"); await one(1, 4, "48,60,64,67,48,60,64,67", "+OCT"); await one(9, 0, "60,67,72,60,67,72", "POW");
await one(1, 0, "60,64,67,60,64,67", "8T: three in a beat", () => turn("K2", 2), 500 / 3); await one(1, 0, "60,64,67,72,76,79,60", "OCT 2", () => turn("K3", 1));
await one(1, 0, "60,64,67,60,64,67", "DIA3"); for (const [k, w] of [[KG, "67,71,74,67,71,74"], [KA, "69,72,76,69,72,76"], [KF, "65,69,72,65,69,72"]]) { keys(k); hears(w, "DIA3, the next key", 6); keys(); render(500); }
tap("ARP"); turn("K3", 1); press(KC); render(700); const same = (want) => { const h = heard(12, 62.5); check([...new Set(h)].sort().join() === want, `HOLD: ${h}`); }; same("60,64,67"); quiet(); shot("arp_hold"); press(KG); render(300); same("67,71,74"); turn("ALGORITHM", 1); same("67,71,74");
await one(1, 0); down("REC"); tap("PLAY"); up("REC"); keys(KC); render(2300); keys(); render(200); tap("REC"); turn("K1", -1); const line = steps(1); check(line.every((v) => [60, 64, 67].includes(v)), "the arp is recorded: " + line);
tap("PLAY"); render(800); tap("PLAY"); check(level(1000) > 0.001 && steps(1).join() === line.join(), "MODE OFF: the track plays it");
console.log("melodee shots:", fs.readdirSync(out).length);
