# Authentication and deployment

## Sign in

Open [Sign up](http://localhost:5173/signup) to register with a full name, valid email and matching 15–128 character passphrase. Use [Login](http://localhost:5173/login) afterwards. The user icon opens the name and email profile and the sign-out action. Registration is open. There is no email ownership verification or password recovery service.

## Storage and session lifecycle

The users collection is independent of the five weather collections. Each account stores name, normalized email, an Argon2id hash, creation timestamp and at most five session identifier digests. Email validation is followed by case folding. A unique index on email enforces uniqueness under concurrent registrations. The server hashes passwords with a fresh salt, 64 MiB of memory, three iterations and parallelism two.

A successful signup or login sets an HttpOnly, SameSite=Strict host-only cookie. The signed JWT contains a user identifier, random session identifier, issuer, audience, issue time and expiration. FastAPI verifies the signature, claims and active digest before serving the eight pages' API data or a report. Sign-out revokes the current digest and clears cookies. Sessions expire after eight hours by default. Logging in on a sixth device removes the oldest digest. The UI restores identity with GET /api/auth/me and returns to login on expiry. Only theme and sidebar preferences are stored in localStorage.

## API

- GET /api/auth/csrf returns a token bound to an HttpOnly nonce cookie and the current session. Fetch a fresh token before each authentication POST.
- POST /api/auth/signup accepts name, email, password and confirm_password. Success returns 201.
- POST /api/auth/login accepts email and password. Success returns 200.
- GET /api/auth/me returns name, email and expires_at in Unix seconds.
- POST /api/auth/logout accepts an empty JSON object and signs out the current session.

POST requests require application/json, a matching Origin, cookies and the X-CSRF-Token header. Authentication JSON has an 8 KiB limit. Registration conflicts return 409, unauthenticated requests 401, invalid CSRF checks 403 and invalid forms 422. The health endpoints and Swagger documentation are public. The weather, location, analytics and report APIs require a session.

## Configuration

Keep MONGODB_URI and AUTH_SECRET private in backend/.env. The setup script generates a random key if blank. Repeat runs preserve a configured key. Changing the signing key and restarting invalidates outstanding tokens. SESSION_SECONDS accepts 60 through 86400. Use one consistent signing key across workers.

For production, set APP_ENV=production and FRONTEND_ORIGIN to the exact HTTPS frontend origin without a trailing slash. Serve the Vite build and proxy /api and /health to FastAPI on the same origin. Leave VITE_API_BASE_URL blank. Use HTTPS throughout the public interface. Production cookies use Secure and the __Host- prefix. Keep request bodies and cookie headers out of logs. Use a database account with only the required permissions after initialization.

Rate limits are per API process over ten minutes. The defaults are 30 login or registration attempts per client IP, eight logins per email and five registrations per email. Successful attempts also count. At most three hash operations run concurrently per process. For multiple workers, configure a shared limit at the trusted gateway and forward client IPs only through trusted proxies. The in-memory counters reset on restart.

Design references include [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [OWASP CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) and [MDN cookie attributes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie).
