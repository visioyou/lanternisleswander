// Lantern Isles entry program (Node 22, standard library only).
// Copies the static game and its screenshots beside this file into the output
// directory (MAKEFUN_OUTPUT_DIR, else /output) and writes dossier.json there
// with the vendored make.fun library, under this bounty's caps.
// Local run:  MAKEFUN_OUTPUT_DIR=out node main.ts

import { cpSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  buildDossier,
  DossierError,
  type DossierCaps,
} from "./vendor/makefun-game.ts";

const here = fileURLToPath(new URL(".", import.meta.url));
const out = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const caps: DossierCaps = {
  text_max_bytes: 163840,
  screenshots: { max: 4, max_bytes: 262144 },
  game_max_files: 993,
  game_max_bytes: 50331648,
  game_path_max_bytes: 1000,
};

mkdirSync(out, { recursive: true });
cpSync(join(here, "game"), join(out, "game"), { recursive: true });
mkdirSync(join(out, "screenshots"), { recursive: true });
if (existsSync(join(here, "screenshots"))) {
  cpSync(join(here, "screenshots"), join(out, "screenshots"), {
    recursive: true,
  });
}

try {
  writeFileSync(join(out, "dossier.json"), buildDossier(out, caps));
  console.log(`dossier.json written to ${join(out, "dossier.json")}`);
} catch (err) {
  if (!(err instanceof DossierError)) throw err;
  const over = err.limit ? ` (cap exceeded: ${err.limit})` : "";
  console.error(`entry refused, no dossier.json written: ${err.message}${over}`);
  console.error(
    `caps in force: text<=${caps.text_max_bytes}B, ` +
      `screenshots<=${caps.screenshots?.max} x ${caps.screenshots?.max_bytes}B, ` +
      `game<=${caps.game_max_files} entries / ${caps.game_max_bytes}B, ` +
      `paths<=${caps.game_path_max_bytes}B`,
  );
  process.exit(1);
}
