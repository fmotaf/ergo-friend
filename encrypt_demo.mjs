/**
 * Criptografa localmente os links privados da demonstração (vídeo + slides)
 * usando PBKDF2-HMAC-SHA256 (600.000 iterações) + AES-256-GCM.
 *
 * Gera apenas o ciphertext em docs/demo/payload.json — nem a senha nem a URL
 * em texto claro são salvos no repositório.
 *
 * Uso interativo (recomendado — não grava senha no histórico do shell):
 *   node encrypt_demo.mjs
 */

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const OUTPUT_PATH = path.join(__dirname, "docs", "demo", "payload.json");
const ITERATIONS = 600_000;
const DEFAULT_SLIDES_URL = "../Apresentacao_A3_ErgoFriend.pdf";

export function encryptPayload(data, password) {
  if (!password || password.length < 6) {
    throw new Error("A senha deve ter pelo menos 6 caracteres.");
  }
  const salt = crypto.randomBytes(16);
  const iv = crypto.randomBytes(12);
  const key = crypto.pbkdf2Sync(password, salt, ITERATIONS, 32, "sha256");

  const cipher = crypto.createCipheriv("aes-256-gcm", key, iv);
  const plaintext = Buffer.from(JSON.stringify(data), "utf8");
  const encrypted = Buffer.concat([cipher.update(plaintext), cipher.final()]);
  const authTag = cipher.getAuthTag();

  // Web Crypto API espera ciphertext || authTag (16 bytes) concatenados
  const combined = Buffer.concat([encrypted, authTag]);

  return {
    configured: true,
    kdf: "PBKDF2-SHA256",
    iterations: ITERATIONS,
    salt: salt.toString("base64"),
    iv: iv.toString("base64"),
    ciphertext: combined.toString("base64"),
  };
}

function promptLine(question) {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  return new Promise((resolve) => {
    rl.question(question, (answer) => {
      rl.close();
      resolve(answer.trim());
    });
  });
}

function promptPassword(question) {
  return new Promise((resolve) => {
    const stdin = process.stdin;
    const stdout = process.stdout;
    stdout.write(question);

    if (!stdin.isTTY) {
      const rl = readline.createInterface({ input: stdin });
      rl.once("line", (line) => {
        rl.close();
        resolve(line.trim());
      });
      return;
    }

    stdin.setRawMode(true);
    stdin.resume();
    stdin.setEncoding("utf8");

    let password = "";
    const onData = (ch) => {
      if (ch === "\r" || ch === "\n") {
        stdin.setRawMode(false);
        stdin.pause();
        stdin.removeListener("data", onData);
        stdout.write("\n");
        resolve(password);
      } else if (ch === "\u0003") {
        // Ctrl+C
        stdin.setRawMode(false);
        stdout.write("\nCancelado.\n");
        process.exit(1);
      } else if (ch === "\u007f" || ch === "\b") {
        if (password.length > 0) {
          password = password.slice(0, -1);
          stdout.write("\b \b");
        }
      } else {
        password += ch;
        stdout.write("*");
      }
    };
    stdin.on("data", onData);
  });
}

async function main() {
  console.log("=== Criptografar links da demonstração (AES-256-GCM) ===\n");

  const videoUrl = await promptLine("URL do vídeo de demonstração (ex.: Google Drive): ");
  if (!videoUrl) {
    console.error("Erro: informe a URL do vídeo.");
    process.exit(1);
  }

  const slidesInput = await promptLine(
    `URL da apresentação PDF [Enter para padrão: ${DEFAULT_SLIDES_URL}]: `
  );
  const slidesUrl = slidesInput || DEFAULT_SLIDES_URL;

  const password = await promptPassword("Defina a senha de acesso (mín. 6 caracteres): ");
  const confirm = await promptPassword("Confirme a senha: ");
  if (password !== confirm) {
    console.error("Erro: as senhas não conferem.");
    process.exit(1);
  }

  console.log("\nDerivando chave (PBKDF2 600.000 iterações) e criptografando...");
  const payload = encryptPayload({ videoUrl, slidesUrl }, password);

  fs.mkdirSync(path.dirname(OUTPUT_PATH), { recursive: true });
  fs.writeFileSync(OUTPUT_PATH, JSON.stringify(payload, null, 2) + "\n", "utf8");

  console.log(`\nPronto! Payload criptografado salvo em: ${OUTPUT_PATH}`);
  console.log("Agora você pode commitar docs/demo/payload.json com segurança.");
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((err) => {
    console.error("Erro:", err.message);
    process.exit(1);
  });
}
