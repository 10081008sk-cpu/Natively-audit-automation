const path = require("node:path");
const { createRequire } = require("node:module");

const sourceDir = process.env.SOURCE_DIR;
if (!sourceDir) {
  throw new Error("SOURCE_DIR must point to the read-only Natively source checkout.");
}
const sourceRequire = createRequire(path.join(sourceDir, "package.json"));

module.exports = {
  root: true,
  parser: sourceRequire.resolve("@typescript-eslint/parser"),
  parserOptions: {
    ecmaVersion: 2022,
    sourceType: "module",
    ecmaFeatures: { jsx: true },
  },
  plugins: ["@typescript-eslint"],
  extends: ["eslint:recommended", "plugin:@typescript-eslint/recommended"],
  env: {
    browser: true,
    node: true,
    es2022: true,
  },
  ignorePatterns: [
    "node_modules/**",
    "dist/**",
    "dist-electron/**",
    "release/**",
    "native-module/target/**",
    "**/* - Backup.ts",
    "**/* - backup*.ts",
    "**/* -  backup*.ts",
  ],
};
