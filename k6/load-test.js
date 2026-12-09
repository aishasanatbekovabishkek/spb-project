import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 50,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.05'],
    checks: ['rate>0.95'],
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://host.docker.internal:8001';

export default function () {
  const searchRes = http.get(
    ⁠ ${BASE_URL}/api/v1/vacancies?query=python ⁠
  );

  check(searchRes, {
    'search is 200': (r) => r.status === 200,
  });

  const randomEmail =
    ⁠ user_${__VU}_${__ITER}_${Date.now()}@test.com ⁠;

  const registerRes = http.post(
    ⁠ ${BASE_URL}/api/v1/auth/register ⁠,
    JSON.stringify({
      email: randomEmail,
      password: 'Password123!',
    }),
    {
      headers: { 'Content-Type': 'application/json' },
    }
  );

  check(registerRes, {
    'register is 201': (r) => r.status === 201,
  });

  sleep(1);
}