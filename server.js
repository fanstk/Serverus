const http = require('http');
const server = http.createServer((req, res) => {
    res.writeHead(200, {'Content-Type': 'text/html; charset=utf-8'});
    res.end('<h1>¡Servidor Node.js funcionando de forma portable en PyStack!</h1>');
});
server.listen(3000, () => console.log('Node en puerto 3000'));
