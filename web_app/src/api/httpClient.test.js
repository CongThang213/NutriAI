import { beforeEach, afterEach, describe, expect, it } from 'vitest';
import MockAdapter from 'axios-mock-adapter';
import { authClient, getApiErrorMessage, publicClient } from './httpClient';
import { getAccessToken, getRefreshToken, setTokens } from './tokenStorage';

describe('authClient', () => {
  let authMock;
  let publicMock;

  beforeEach(() => {
    setTokens({ accessToken: 'old-access', refreshToken: 'old-refresh' });
    authMock = new MockAdapter(authClient);
    publicMock = new MockAdapter(publicClient);
    // The backend accepts only the refreshed access token.
    authMock.onGet().reply((config) =>
      config.headers.Authorization === 'Bearer new-access' ? [200, { ok: true }] : [401, {}]
    );
    publicMock.onPost('/api/v1/auth/refresh').reply(200, { access_token: 'new-access', refresh_token: 'new-refresh' });
  });

  afterEach(() => {
    authMock.restore();
    publicMock.restore();
  });

  const refreshCalls = () => publicMock.history.post.length;

  it('sends the stored access token as a Bearer header', async () => {
    authMock.reset();
    authMock.onGet().reply(200, {});
    await authClient.get('/anything');
    expect(authMock.history.get[0].headers.Authorization).toBe('Bearer old-access');
  });

  it('refreshes once on 401, retries the request and stores the new tokens', async () => {
    const response = await authClient.get('/protected');
    expect(response.data).toEqual({ ok: true });
    expect(refreshCalls()).toBe(1);
    expect(JSON.parse(publicMock.history.post[0].data)).toEqual({ refresh_token: 'old-refresh' });
    expect(getAccessToken()).toBe('new-access');
    expect(getRefreshToken()).toBe('new-refresh');
  });

  it('shares a single refresh between concurrent 401 responses', async () => {
    const results = await Promise.all([authClient.get('/a'), authClient.get('/b'), authClient.get('/c')]);
    expect(results.every((r) => r.data.ok)).toBe(true);
    expect(refreshCalls()).toBe(1);
  });

  it('clears tokens and rejects when the refresh fails', async () => {
    publicMock.reset();
    publicMock.onPost('/api/v1/auth/refresh').reply(401, {});
    await expect(authClient.get('/protected')).rejects.toBeTruthy();
    expect(getAccessToken()).toBeNull();
    expect(getRefreshToken()).toBeNull();
  });

  it('does not loop when the retried request still returns 401', async () => {
    authMock.reset();
    authMock.onGet().reply(401, {});
    await expect(authClient.get('/protected')).rejects.toBeTruthy();
    expect(refreshCalls()).toBe(1);
  });

  it('does not try to refresh on non-401 errors', async () => {
    authMock.reset();
    authMock.onGet().reply(500, {});
    await expect(authClient.get('/boom')).rejects.toBeTruthy();
    expect(refreshCalls()).toBe(0);
  });

  it('rejects without calling the API refresh when no refresh token is stored', async () => {
    setTokens({ accessToken: 'old-access', refreshToken: '' });
    await expect(authClient.get('/protected')).rejects.toBeTruthy();
    expect(refreshCalls()).toBe(0);
  });
});

describe('getApiErrorMessage', () => {
  const err = (data) => ({ response: { data } });

  it('joins validation details', () => {
    expect(getApiErrorMessage(err({ error: { details: [{ msg: 'a' }, { msg: 'b' }] } }))).toBe('a, b');
  });

  it('uses a string detail', () => {
    expect(getApiErrorMessage(err({ detail: 'Không có quyền' }))).toBe('Không có quyền');
  });

  it('falls back to the message field, then the default', () => {
    expect(getApiErrorMessage(err({ message: 'oops' }))).toBe('oops');
    expect(getApiErrorMessage({}, 'mặc định')).toBe('mặc định');
  });
});
