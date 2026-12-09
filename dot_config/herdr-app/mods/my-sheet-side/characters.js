// The character on an agent card: which one an agent gets and the pictures of its current status.
// Layout options: `agent_theme` (pixel | fantasy | anime | pets | gif | all: the pool Auto draws
// from) and `agent_sprite` (auto | 1..4: a place in the theme).
//   pixel, fantasy, anime  SVG frames shipped in ./sprites (make_sprites.py, make_themes.py)
//   pets                   Herdr Pets' species (./pets, MIT), drawn here and written once as SVGs
//                          under data/my-sheet-side/pets
//   gif                    any `<character>-<status>.gif` dropped into data/agent-gifs (status: idle,
//                          working, done, blocked). That folder is outside the dotfiles repo, so
//                          art that can't be published stays on the machine.
import { appHome, checking, exec, layoutOptions, readTextFile, writeTextFile } from "herdr";
import { EYES, HATS, SPECIES, compose } from "./pets/sprites.js";
import { toRuns } from "./pets/runs.js";

const FILES = {
  pixel: ["robot", "cat", "duck", "ghost"],
  fantasy: ["wizard", "elf", "knight"],
  anime: ["sakura", "kaito", "neko"],
};
// Vector sprites carry more detail than a 16px grid, so they fill the sprite box.
const VECTOR = new Set([...FILES.fantasy, ...FILES.anime]);
// Sprites with no s2 frame sleep perfectly still (see sprites/make_sprites.py).
const STILL_IDLE = new Set(["cat", "ghost"]);

// Opacity ranges for the bottom and the top frame; both clamp to 0..1, so a swap reads as a step.
// SWAP: half the time each. The swing is far past 0..1 (as Herdr Pets does) so both frames cross
// within a fraction of a drawn frame: a narrow swing left one frame with both half see-through.
// BLINK: the top shows almost always; the bottom is a short blink once per period.
const SWAP = [[501, -500], [-500, 501]];
const BLINK = [[3, -23], [-1, 25]];
// Working and blocked move (b under a); done rests awake and blinks (c under a); idle sleeps (s2 under s1).
const FILE_POSE = {
  working: { frames: ["b", "a"], motion: SWAP, period: 640 },
  blocked: { frames: ["b", "a"], motion: SWAP, period: 380 },
  done: { frames: ["c", "a"], motion: BLINK, period: 4200 },
  idle: { frames: ["s2", "s1"], motion: SWAP, period: 3600 },
};

// Pets: only working and needs-you move, as in Herdr Pets (done cheers, idle sleeps, both still).
const PET_POSE = { working: ["work", 800], blocked: ["blocked", 700], done: ["done", 0], idle: ["idle", 0] };
const PET_DIR = "data/my-sheet-side/pets";
// Bump when the pets' art or toSvg changes, so old files aren't shown for new looks.
const PET_VERSION = 1;
const HAT_IDS = Object.keys(HATS);
const EYE_IDS = Object.keys(EYES);

const GIF_DIR = "data/agent-gifs";
const GIF_STATES = ["idle", "working", "done", "blocked"];
const GIF_RELIST_MS = 20000;

function hash(text, seed = 0) {
  let h = seed >>> 0;
  for (const ch of text) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return h;
}

// A pet's grid as an SVG (after Herdr Pets' store.js). The declared size is what GPUI rasterizes at.
function petSvg(pet, pose, frame) {
  const { grid, dy } = compose(pet, pose, frame);
  const rects = toRuns(grid).map(({ x, y, w, c }) => {
    const fill = c.length === 9 ? `fill="${c.slice(0, 7)}" fill-opacity="${(parseInt(c.slice(7), 16) / 255).toFixed(3)}"` : `fill="${c}"`;
    return `<rect x="${x}" y="${y + dy}" width="${w}" height="1" ${fill}/>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="192" height="192" shape-rendering="crispEdges">${rects.join("")}</svg>`;
}

export class Characters {
  // cx: the AsyncContext from init(), which may start timers and tasks from a render.
  constructor(cx) {
    this.cx = cx;
    this.ready = new Set();
    this.asked = new Set();
    this.gifs = new Map(); // character -> Set of statuses it has a GIF for
    this.listedAt = 0;
    this.listing = false;
  }

  // The names an agent may get: "robot" (a shipped sprite), "pets:owl", "gif:crew-luffy".
  pool(theme) {
    if (theme === "pets") return SPECIES.map(s => `pets:${s.id}`);
    if (theme === "gif") {
      this.listGifs();
      const names = [...this.gifs.keys()].sort().map(n => `gif:${n}`);
      return names.length ? names : FILES.pixel;
    }
    if (theme === "all") return [...Object.values(FILES).flat(), ...this.pool("pets")];
    return FILES[theme] ?? FILES.pixel;
  }

  nameFor(a) {
    const options = layoutOptions();
    const pool = this.pool(options.agent_theme);
    // A choice holds six values at most, so one character is picked by its place in the theme.
    return pool[Number(options.agent_sprite) - 1] ?? pool[hash(a.address) % pool.length];
  }

  // What to draw for an agent: layers bottom to top ({ path, loop } with loop null for a still
  // picture), the inset inside the 50px sprite box, and whether the card adds its own status marks
  // (pets draw their own Zz and !). Null until the pictures exist.
  art(a, status) {
    const name = this.nameFor(a);
    if (name.startsWith("pets:")) return this.pet(a, name.slice(5), status);
    if (name.startsWith("gif:")) return this.gif(name.slice(4), status);
    const pose = FILE_POSE[status];
    const path = f => `mods/my-sheet-side/sprites/${name}-${f}.svg`;
    const inset = VECTOR.has(name) ? 1 : 5;
    if (status === "idle" && STILL_IDLE.has(name)) return { layers: [{ path: path("s1"), loop: null }], inset, marks: true };
    return {
      layers: pose.frames.map((f, i) => ({ path: path(f), loop: { from: pose.motion[i][0], to: pose.motion[i][1], period: pose.period, easing: "linear" } })),
      inset,
      marks: true,
    };
  }

  pet(a, species, status) {
    // Eyes and hat are the agent's own, so two owls rarely look alike. Half the pets wear a hat.
    const hat = hash(a.address, 7) % 2 ? HAT_IDS[hash(a.address, 11) % HAT_IDS.length] : null;
    const pet = { species, rarity: "common", eyes: EYE_IDS[hash(a.address, 3) % EYE_IDS.length], hat, shiny: false };
    const [pose, period] = PET_POSE[status];
    const frames = period ? [0, 1] : [0];
    const paths = frames.map(f => {
      const path = `${PET_DIR}/v${PET_VERSION}-${species}-${pet.eyes}-${hat ?? "none"}-${pose}-${f}.svg`;
      this.ensure(path, () => petSvg(pet, pose, f));
      return path;
    });
    if (!paths.every(p => this.ready.has(p))) return null;
    return {
      layers: paths.map((path, i) => ({ path, loop: period ? { from: SWAP[i][0], to: SWAP[i][1], period, easing: "linear" } : null })),
      inset: 3,
      marks: false,
    };
  }

  gif(name, status) {
    const has = this.gifs.get(name);
    if (!has) return null;
    // A set without a pose for this status shows its resting one.
    const state = [status, "idle", "working", ...has].find(s => has.has(s));
    return { layers: [{ path: `${GIF_DIR}/${name}-${state}.gif`, loop: null }], inset: 1, marks: true };
  }

  // Writes a generated picture once; the card redraws when it is there.
  ensure(path, make) {
    // `herdr-app check` ends before async work does: it writes nothing.
    if (this.ready.has(path) || this.asked.has(path) || checking()) return;
    this.asked.add(path);
    this.cx.timer.after(0, cx => cx.spawn(async cx => {
      try {
        const file = `${appHome()}/${path}`;
        const old = await readTextFile(file);
        if (!(typeof old === "string" && old.startsWith("<svg") && old.endsWith("</svg>"))) await writeTextFile(file, make(), old);
        this.ready.add(path);
        cx.notify();
      } catch (e) {
        // Left asked: the card shows no character rather than retrying on every draw.
        console.error(`my-sheet-side: can't write ${path}: ${e?.message ?? e}`);
      }
    }));
  }

  // Reads which GIFs the folder holds, again every so often while the GIF theme is shown.
  listGifs() {
    if (this.listing || checking() || Date.now() - this.listedAt < GIF_RELIST_MS) return;
    this.listing = true;
    this.cx.timer.after(0, cx => cx.spawn(async cx => {
      try {
        const r = await exec("sh", ["-c", 'ls "$1" 2>/dev/null || true', "gifs", `${appHome()}/${GIF_DIR}`]);
        const found = new Map();
        for (const line of (r.stdout ?? "").split("\n")) {
          const m = line.match(/^(.+)-([a-z]+)\.gif$/);
          if (!m || !GIF_STATES.includes(m[2])) continue;
          if (!found.has(m[1])) found.set(m[1], new Set());
          found.get(m[1]).add(m[2]);
        }
        const before = [...this.gifs].map(([n, s]) => `${n}:${[...s].sort()}`).sort().join("|");
        const after = [...found].map(([n, s]) => `${n}:${[...s].sort()}`).sort().join("|");
        this.gifs = found;
        if (before !== after) cx.notify();
      } catch (e) {
        console.error(`my-sheet-side: can't list ${GIF_DIR}: ${e?.message ?? e}`);
      } finally {
        this.listedAt = Date.now();
        this.listing = false;
      }
    }));
  }
}
