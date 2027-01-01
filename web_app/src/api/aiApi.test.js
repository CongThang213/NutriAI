import { beforeEach, describe, expect, it } from 'vitest';
import MockAdapter from 'axios-mock-adapter';

import { aiClient } from './aiApi';
import { getApiErrorMessage, publicClient } from './httpClient';
import { clearTokens, getAccessToken, setTokens } from './tokenStorage';

describe('aiClient auth interceptors', () => {
  const aiMock = new MockAdapter(aiClient);
  const publicMock = new MockAdapter(publicClient);

  beforeEach(() => {
    aiMock.reset();
    publicMock.reset();
    clearTokens();
  });

  it('attaches Bearer access token to outgoing aiClient requests', async () => {
    setTokens({ accessToken: 'ai-token-1', refreshToken: 'refresh-1' });
    let seenAuth = null;

    aiMock.onPost('/vision/calculate-nutrition').reply((config) => {
      seenAuth = config.headers.Authorization;
      return [200, { ok: true }];
    });

    const response = await aiClient.post('/vision/calculate-nutrition', { quantity: 1 });
    expect(response.data).toEqual({ ok: true });
    expect(seenAuth).toBe('Bearer ai-token-1');
  });

  it('refreshes token on 401 and retries request on aiClient', async () => {
    setTokens({ accessToken: 'expired-token', refreshToken: 'valid-refresh' });

    aiMock.onPost('/vision/analyze').replyOnce(401, { detail: 'Token expired' });
    publicMock.onPost('/api/v1/auth/refresh').replyOnce(200, {
      access_token: 'new-access-token',
      refresh_token: 'new-refresh-token',
    });
    aiMock.onPost('/vision/analyze').replyOnce((config) => {
      expect(config.headers.Authorization).toBe('Bearer new-access-token');
      return [200, { is_food: true }];
    });

    const response = await aiClient.post('/vision/analyze', {});
    expect(response.data).toEqual({ is_food: true });
    expect(getAccessToken()).toBe('new-access-token');
  });

  it('returns friendly Vietnamese message for HTTP 429', () => {
    const msg = getApiErrorMessage({ response: { status: 429, data: {} } });
    expect(msg).toContain('quá nhanh');
  });

  it('reuses newer tokens saved by another tab instead of logging out when refresh fails', async () => {
    setTokens({ accessToken: 'old-access', refreshToken: 'old-refresh' });

    aiMock.onPost('/vision/calculate-nutrition').replyOnce(401, { detail: 'expired' });
    publicMock.onPost('/api/v1/auth/refresh').replyOnce(() => {
      // Simulate another tab having already rotated and persisted newer tokens
      setTokens({ accessToken: 'tab2-access', refreshToken: 'tab2-refresh' });
      return [401, { detail: 'Refresh token already used' }];
    });
    aiMock.onPost('/vision/calculate-nutrition').replyOnce((config) => {
      expect(config.headers.Authorization).toBe('Bearer tab2-access');
      return [200, { ok: true, from: 'tab2' }];
    });

    const response = await aiClient.post('/vision/calculate-nutrition', { quantity: 1 });
    expect(response.data).toEqual({ ok: true, from: 'tab2' });
    expect(getAccessToken()).toBe('tab2-access');
  });
});
