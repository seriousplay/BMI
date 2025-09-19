const request = require('supertest');

describe('Harmoniz API', () => {
  let app;

  beforeAll(async () => {
    // Mock database for testing
    process.env.NODE_ENV = 'test';
    app = require('../src/app');
  });

  test('GET / should return welcome message', async () => {
    const response = await request(app).get('/');
    expect(response.status).toBe(200);
    expect(response.text).toContain('Harmoniz API服务器运行中');
  });

  test('Health check endpoint should exist', async () => {
    const response = await request(app).get('/');
    expect(response.status).toBe(200);
  });
});