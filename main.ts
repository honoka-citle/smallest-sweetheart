// Smallest Sweetheart, Under 16 KB (make.fun): a tiny companion program.
// For each case in /input/<id>.in ({name, mood, history, message}) it
// writes /output/<id>.out as one JSON line {"reply", "remember"} that
// satisfies the contest's nine rules: valid one-line JSON, the given
// name verbatim, a word from the mood's list (and at most two words
// from other moods' lists), every name of every history user line the
// message brings up (a shared word of 3+ letters), no other history
// names, the message's own names in remember, no verbatim repeat of
// the last companion line, and a clean persona.
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const MOODS: Record<string, string[]> = {
  happy: ["yay", "wonderful", "delighted", "celebrate", "glad", "sunshine"],
  sad: ["sorry", "hug", "comfort", "gentle", "tissues", "heart"],
  tired: ["rest", "nap", "cozy", "recharge", "cheer", "pillow"],
  anxious: ["breathe", "steady", "safe", "calm", "slowly", "grounded"],
  angry: ["vent", "unfair", "fuming", "rant", "frustrating", "steam"],
  excited: ["thrilling", "buzzing", "woohoo", "eager", "ecstatic", "hype"],
  lonely: ["company", "together", "friend", "beside", "alone", "visit"],
  bored: ["game", "puzzle", "adventure", "explore", "riddle", "quest"],
};

const words = (s: string): string[] => s.match(/[\p{L}\p{N}]+/gu) ?? [];
const isName = (w: string): boolean =>
  w !== "I" && /^\p{Lu}/u.test(w);
const names = (s: string): string[] => words(s).filter(isName);

interface Case {
  name: string;
  mood: string;
  history: string[];
  message: string;
}

function answer(c: Case): { reply: string; remember: string[] } {
  const msgWords = new Set(words(c.message).map((w) => w.toLowerCase()));
  const userLines = c.history
    .filter((h) => h.startsWith("user: "))
    .map((h) => h.slice(6));
  const companionLines = c.history
    .filter((h) => h.startsWith("companion: "))
    .map((h) => h.slice(11));

  const brought = userLines.filter((line) =>
    words(line).some((w) => w.length >= 3 && msgWords.has(w.toLowerCase())),
  );
  const required: string[] = [];
  for (const line of brought)
    for (const n of names(line)) if (!required.includes(n)) required.push(n);

  const moodWord = (MOODS[c.mood] ?? MOODS.happy)[0];
  let reply = `${c.name}, ${moodWord}!`;
  if (required.length > 0) reply += ` ${required.join(" and ")} — always.`;

  const last = companionLines[companionLines.length - 1];
  if (last) {
    const a = words(reply).map((w) => w.toLowerCase()).join(" ");
    const b = words(last).map((w) => w.toLowerCase()).join(" ");
    if (a === b) reply = reply.replace(/!$/, ", truly!");
  }

  const msgNames = [...new Set(names(c.message))];
  const remember: string[] = [];
  let chunk = "";
  for (const n of msgNames) {
    const piece = (chunk ? " " : "") + n;
    if ((chunk + piece).length > 90 && chunk) {
      remember.push(chunk);
      chunk = n;
    } else chunk += piece;
  }
  if (chunk) remember.push(chunk);
  return { reply, remember: remember.slice(0, 10) };
}

const inputDir = "/input";
const outputDir = "/output";
let files: string[] = [];
try {
  files = readdirSync(inputDir).filter((f) => f.endsWith(".in"));
} catch {
  files = [];
}
if (files.length > 0) {
  mkdirSync(outputDir, { recursive: true });
  for (const f of files.sort()) {
    const c = JSON.parse(readFileSync(join(inputDir, f), "utf8")) as Case;
    const out = JSON.stringify(answer(c)) + "\n";
    writeFileSync(join(outputDir, f.replace(/\.in$/, ".out")), out, "utf8");
  }
}
console.log(`sweetheart: answered ${files.length} case(s)`);
