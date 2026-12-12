import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { fileURLToPath } from 'node:url';

const port = Number(process.env.STREAM_PORT ?? 18010);
const samplePath = fileURLToPath(new URL('../sample_events.jsonl', import.meta.url));
const events = readFileSync(samplePath, 'utf8')
  .split(/\r?\n/)
  .filter(Boolean);

const server = createServer((request, response) => {
  if (request.url === '/health') {
    response.writeHead(200, { 'Content-Type': 'application/json' });
    response.end(JSON.stringify({ status: 'ok', events: events.length }));
    return;
  }

  if (request.url?.startsWith('/recentchange')) {
    response.writeHead(200, {
      'Content-Type': 'text/event-stream; charset=utf-8',
      'Cache-Control': 'no-cache, no-transform',
      Connection: 'keep-alive',
      'Access-Control-Allow-Origin': '*',
    });
    response.write(': connected\n\n');

    let index = 0;
    const timer = setInterval(() => {
      response.write(`data: ${events[index % events.length]}\n\n`);
      index += 1;
    }, 75);

    request.on('close', () => clearInterval(timer));
    return;
  }

  response.writeHead(404);
  response.end();
});

server.listen(port, '127.0.0.1');
