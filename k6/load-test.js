import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 50,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.05'],
  },
};

const BASE_URL = 'http://host.docker.internal:8001';

export default function () {
  // 1. Ищем вакансии. Параметр называется query, а не search. Путь: /api/v1/vacancies
  const searchRes = http.get(`${BASE_URL}/api/v1/vacancies?query=python`);
  check(searchRes, {
    'search is 200': (r) => r.status === 200,
  });
  if (searchRes.status !== 200) {
    console.log('SEARCH ERROR:', searchRes.status, searchRes.body);
  }

  // 2. Регистрация. Путь: /api/v1/auth/register
  const randomEmail = `user_${Math.random().toString(36).substring(7)}@test.com`;
  const payload = JSON.stringify({
    email: randomEmail,
    password: 'Password123!'
  });
  const params = { headers: { 'Content-Type': 'application/json' } };
  
  const registerRes = http.post(`${BASE_URL}/api/v1/auth/register`, payload, params);
  check(registerRes, {
    'register is 2xx or 400': (r) => r.status >= 200 && r.status < 300 || r.status === 400 || r.status === 409, 
    // 409 Conflict - если email уже существует
  });
  if (registerRes.status >= 300 && registerRes.status !== 400 && registerRes.status !== 409) {
    console.log('REGISTER ERROR:', registerRes.status, registerRes.body);
  }

  sleep(1);
}