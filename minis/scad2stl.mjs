// OpenSCAD runner for printkit: turns one .scad file into a binary STL using the WebAssembly build
// of OpenSCAD, so no OpenSCAD install is needed.
//
//   setup (once, in this folder or any folder above it):   npm install openscad-wasm-prebuilt
//   usage:                                                 node scad2stl.mjs in.scad out.stl [-D name=value ...]
//
// printkit calls this for you (Component("x", scad("x.scad"))  or  printkit scad x.scad -o x.stl).
// One file only: `include <...>` / `use <...>` of other files and text() are not available here.
import fs from "node:fs";

const [inp, out, ...extra] = process.argv.slice(2);
if (!inp || !out) {
  console.error("usage: node scad2stl.mjs in.scad out.stl [-D name=value ...]");
  process.exit(2);
}
let createOpenSCAD;
try {
  ({ createOpenSCAD } = await import("openscad-wasm-prebuilt"));
} catch (e) {
  console.error("OpenSCAD engine missing. Run once:  npm install openscad-wasm-prebuilt");
  process.exit(3);
}
const log = [];
const scad = await createOpenSCAD({ print: (t) => log.push(t), printErr: (t) => log.push(t) });
const inst = scad.getInstance();
inst.FS.writeFile("/in.scad", fs.readFileSync(inp));
let code;
try {
  code = inst.callMain(["/in.scad", "--backend=manifold", "--export-format=binstl", ...extra, "-o", "/out.stl"]);
} catch (e) {
  code = "crash: " + e;
}
if (code !== 0) {
  console.error(log.slice(-15).join("\n"));
  console.error("OpenSCAD exit: " + code);
  process.exit(1);
}
fs.writeFileSync(out, inst.FS.readFile("/out.stl"));
