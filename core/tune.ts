// The composer of the story band (core/music.ts): it writes a new song for every video.
// The same seed always gives the same song, so a video keeps its music from draft to draft; another seed gives another song.
// Everything is chosen per video: key, tempo, swing, chords, the tune, the bass pattern and who plays. The three versions
// (sneaky, bright, tiptoe) share one motif, so the moods of a video sound like the same song.
export type Kind = 'sneaky' | 'bright' | 'tiptoe';
export type Lead = 'marimba' | 'pizz' | 'clarinet' | 'celesta' | 'bassoon';
export type Bar = { bass: number; strings: number[]; tune: (number | null)[]; answer: (number | null)[] };   // semitones above the key; tune and answer: 8 eighths
export type Song = { key: string; bpm: number; swing: number; groove: 'oompah' | 'tango' | 'walk'; lead: Lead; reply: Lead; bars: Record<Kind, Bar[]> };

type Chord = [root: number, third: number, fifth: number];
const C: Record<string, Chord> = {
  i: [0, 3, 7], iv: [5, 3, 7], V: [7, 4, 7], VI: [8, 4, 7], VII: [10, 4, 7], III: [3, 4, 7], N: [1, 4, 7], iio: [2, 3, 6],
  I: [0, 4, 7], IV: [5, 4, 7], ii: [2, 3, 7], vi: [9, 3, 7], iii: [4, 3, 7], II: [2, 4, 7],
};
// four bars that stay open, and four that come home
const CHORDS: Record<Kind, { open: string[]; home: string[] }> = {
  sneaky: { open: ['i i iv V', 'i VI iv V', 'i V i V', 'i VII VI V', 'i iv i V', 'i i N V', 'i III iv V'], home: ['i VI V i', 'iv i V i', 'i iv V i', 'VI iv V i', 'i N V i', 'III VI V i', 'i iio V i'] },
  bright: { open: ['I IV I V', 'I vi ii V', 'I I IV V', 'I iii IV V', 'I II IV V', 'I V vi V'], home: ['I IV V I', 'vi ii V I', 'IV I V I', 'I vi V I', 'I II V I'] },
  tiptoe: { open: ['i N i V', 'i i N V', 'i iio i V', 'i VI N V'], home: ['i N V i', 'i iio V i', 'VI N V i', 'i iv V i'] },
};
// rhythms of one bar, in eighths: x plays
const START = ['x.x.xx..', 'x.xxx...', 'x..xx.x.', 'xxx.x...', 'x.xx..x.', 'x...xxx.', 'x..x..x.', 'xx.xx...'];
const REST = ['x.x.x...', 'x..xx...', 'xx.x....', 'x.......', 'x...x...', 'x.xx....'];
const MINOR = [0, 2, 3, 5, 7, 8, 10], MAJOR = [0, 2, 4, 5, 7, 9, 11];
const mod = (a: number, n: number) => ((a % n) + n) % n;

export function compose(seed: string): Song {
  let h = 2166136261;
  for (const c of seed) h = Math.imul(h ^ c.codePointAt(0)!, 16777619) >>> 0;
  const rnd = () => { h = (h + 0x6d2b79f5) >>> 0; let x = Math.imul(h ^ (h >>> 15), h | 1); x ^= x + Math.imul(x ^ (x >>> 7), x | 61); return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
  const pick = <T>(a: readonly T[]) => a[Math.floor(rnd() * a.length)];

  const key = pick(['D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A']), bpm = 104 + Math.floor(rnd() * 23), swing = pick([2 / 3, 2 / 3, 0.6, 0.5]);
  const groove = pick(['oompah', 'oompah', 'tango', 'walk'] as const), lead = pick(['marimba', 'pizz', 'clarinet', 'celesta'] as const);
  const reply = pick((['bassoon', 'bassoon', 'clarinet', 'pizz', 'marimba'] as const).filter((x) => x !== lead));

  // the motif: two bars of rhythm and the path of the melody, in steps of the scale from where the chord is
  const rhythm = [pick(START), pick(REST)], from = pick([0, 2, 4]);
  const path = rhythm.map((r) => { let d = from; return [...r].map((c, i) => { if (c === 'x' && i) d += pick([-2, -1, -1, 1, 1, 2, 3]); if (d > 7 || d < -2) d = from; return d; }); });
  const slide = rnd() < 0.7, turn = pick([1, -1]), end = pick(['x..x..x.', 'x.x.x...', 'x...x...']), last = pick([[0, 7, 0], [7, 4, 0], [4, 2, 0], [0, 4, 7]]);

  const write = (kind: Kind): Bar[] => {
    const names = [...pick(CHORDS[kind].open).split(' '), ...pick(CHORDS[kind].home).split(' ')];
    const bars = names.map((name, b): Bar => {
      const [root, third, fifth] = C[name], tones = [root, root + third, root + fifth].map((n) => mod(n, 12));
      const scale = (kind === 'bright' ? MAJOR : MINOR).map((n) => (kind !== 'bright' && name === 'V' && n === 10 ? 11 : n));
      const fit = (n: number, set: number[]) => { for (let k = 0; k < 12; k++) for (const x of [n - k, n + k]) if (set.includes(mod(x, 12))) return x; return n; };
      const step = (d: number) => scale[mod(d, 7)] + 12 * Math.floor(d / 7);
      const home = scale.reduce((a, n, i) => (Math.abs(n - root) < Math.abs(scale[a] - root) ? i : a), 0), base = home > 4 ? home - 7 : home;
      const closing = b === 7, r = closing ? end : rhythm[b % 2], strong = (i: number) => i % 4 === 0;
      let j = 0;
      const tune = [...r].map((c, i): number | null => {
        if (c !== 'x') return null;
        if (closing) return step(last[j++]);                                                       // the end: always home
        const d = path[b % 2][i], mirrored = b >= 4 && b % 4 >= 2 ? from + turn * (d - from) : d;   // the second half answers the first
        let n = step(base + mirrored);
        while (n > 15) n -= 12;
        while (n < -3) n += 12;
        return strong(i) ? fit(n, tones) : fit(n, [...scale, ...tones]);
      });
      // a note that slides into the strong one from a semitone below: the sneaky touch
      if (slide && kind !== 'bright') for (const i of [4]) { const next = tune[i]; if (next != null && tune[i - 1] != null) tune[i - 1] = next - 1; }
      if (kind === 'tiptoe') for (let i = 0; i < 8; i++) if (!strong(i) && !(i === 6 && b % 2)) tune[i] = null;   // only the steps of the motif
      const voiced = [third, fifth].map((n) => mod(root + n, 12)).map((n) => (n < 3 ? n + 12 : n)).sort((x, y) => x - y);
      return { bass: root > 7 ? root - 12 : root, strings: voiced, tune, answer: Array(8).fill(null) };
    });
    // no wild jumps: a note that is far from the one before moves to its nearest octave
    let prev: number | null = null;
    for (const bar of bars.slice(0, 7)) bar.tune = bar.tune.map((n) => {
      if (n === null) return n;
      if (prev !== null && Math.abs(n - prev) > 7) { const p = prev, near = [n - 12, n, n + 12].filter((x) => x >= -5 && x <= 16); n = near.reduce((x, y) => (Math.abs(y - p) < Math.abs(x - p) ? y : x), n); }
      return (prev = n);
    });
    // the other instrument answers where the tune breathes
    bars.forEach((bar, b) => {
      const free = [6, 7].every((i) => bar.tune[i] === null) && bar.tune[5] === null;
      if (!free || b % 2 === 0 || b === 7) return;
      const t = bars[(b + 1) % 8].bass;
      bar.answer[6] = mod(t, 12) + (rnd() < 0.5 ? 2 : 7); bar.answer[7] = mod(t, 12) + (kind === 'bright' ? 2 : -1);
      if (kind === 'bright') bar.answer = bar.answer.map((n) => (n === null ? n : MAJOR.includes(mod(n, 12)) ? n : n - 1));
    });
    return bars;
  };
  return { key, bpm, swing, groove, lead, reply, bars: { sneaky: write('sneaky'), bright: write('bright'), tiptoe: write('tiptoe') } };
}
