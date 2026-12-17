const CubejsServer = require('@cubejs-backend/server');
new CubejsServer().listen().then(({ version, port }) => console.log(`Cube ${version} on ${port}`));
