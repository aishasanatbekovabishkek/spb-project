import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 50, // 50 виртуальных пользователей
  duration: '30s', // в течение 30 секунд
};

export default function () {

  const BASE_URL = 'http://localhost:8000';
  
  // 1. Поиск вакансий
  const searchRes = http.get(⁠ ${BASE_URL}/api/vacancies?search=python&mode=demo ⁠);
  check(searchRes, {
    'search is 200': (r) => r.status === 200,
  });

  // 2. Регистрация
  const randomEmail = ⁠ user_${Math.random().toString(36).substring(7)}@test.com ⁠;
  const payload = JSON.stringify({
    email: randomEmail,
    password: 'Password123!',
    full_name: 'Test User'
  });
  const params = { headers: { 'Content-Type': 'application/json' } };
  
  const registerRes = http.post(⁠ ${BASE_URL}/api/auth/register ⁠, payload, params);
  

  check(registerRes, {
    'register is 201': (r) => r.status === 201,
  });

  sleep(1);
}