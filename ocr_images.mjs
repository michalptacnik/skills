import fs from 'node:fs/promises';
import path from 'node:path';
import { createWorker } from './node_modules/tesseract.js/src/index.js';

const [, , lang, outPath, ...imagePaths] = process.argv;

if (!lang || !outPath || imagePaths.length === 0) {
  console.error('Usage: node ocr_images.mjs <lang> <out.json> <image1> [image2 ...]');
  process.exit(1);
}

const worker = await createWorker(lang);
const pages = [];

for (const imagePath of imagePaths) {
  const result = await worker.recognize(imagePath);
  pages.push({
    image: path.basename(imagePath),
    text: result.data.text ?? '',
  });
}

await worker.terminate();
await fs.writeFile(outPath, JSON.stringify({ lang, pages }, null, 2), 'utf8');
