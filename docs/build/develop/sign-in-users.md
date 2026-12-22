# 🔑 Sign in users

Let the public and businesses sign in with Defra ID, let Defra staff sign in with Microsoft Entra ID, and call
Microsoft APIs such as Graph without storing a client secret.

**How to get it:** 🟡 On request. Defra ID needs onboarding with the Defra ID team. Entra ID needs an app registration,
which CCoE sets up. Neither is run by CDP: CDP provides what your service needs to connect to them.

🧩 **Design patterns:** [Public users with Defra ID](../../architecture/patterns/public-users-defra-id.md),
[Internal users with Entra ID](../../architecture/patterns/internal-users-entra-id.md), and
[Public and internal frontends](../../architecture/patterns/public-and-internal-frontends.md): how the pieces fit
together, and what to decide first.

## Choose a sign-in service

| Your users | Use | Who sets it up |
| --- | --- | --- |
| The public, farmers, businesses | **Defra ID** | The Defra ID team onboards your service |
| Defra staff | **Microsoft Entra ID** | CCoE creates an app registration for your service |
| Both | Both. Several CDP services already do this | Both teams |

Whichever you use, sign-in happens in a **frontend**. If a backend needs to know who the user is, the frontend sends
the user's access token with its requests, and the backend checks it.

## Sign in the public with Defra ID

1. Read the Defra ID team's
   [technical onboarding guide](../../assets/downloads/defra-id-technical-onboarding-guide-v1.1.pdf),
   and start onboarding with them. They configure your service in Defra ID, including the callback addresses it
   can return users to.
2. Build the OpenID Connect sign-in flow in your frontend. Start from a working example:

   | Example | Shows |
   | --- | --- |
   | [`cdp-defra-id-demo`](https://github.com/DEFRA/cdp-defra-id-demo) | A minimal CDP frontend using Defra ID, working with both stubs |
   | [`marine-licensing-frontend`](https://github.com/DEFRA/marine-licensing-frontend) | Defra ID and Entra ID together, organisation relationships, and passing the token to a [backend](https://github.com/DEFRA/marine-licensing-backend) that checks it |
   | [`btms-portal-frontend`](https://github.com/DEFRA/btms-portal-frontend) | Defra ID and Entra ID together, and reading organisations from the ID token |

3. Check sign-in against real Defra ID by deploying to `test`. `dev` is connected to a stub instead.

### Which Defra ID each environment uses

| Environment | Defra ID |
| --- | --- |
| Your machine | The CDP stub, the Defra ID team's stub, or real Defra ID with a `localhost` callback that the Defra ID team adds for you |
| `dev` | The [CDP Defra ID stub](https://github.com/DEFRA/cdp-defra-id-stub) |
| `test` | Real Defra ID: its test service |
| `perf-test`, `ext-test` | Real Defra ID: its pre-production service |
| `prod` | Live Defra ID |

Each environment's Defra ID domains are already on every service's
[proxy allow list](call-services-outside-cdp.md#already-allowed), so you don't need to request them.

The CDP stub is a simplified version of Defra ID for early development and automated tests. It has
[an API](https://github.com/DEFRA/cdp-defra-id-stub?tab=readme-ov-file#api) for setting up test users, which also
lets you performance-test without depending on other services.

### Get the details right

The [FCP Defra ID stub](https://github.com/DEFRA/fcp-defra-id-stub) shows good practice for any OpenID Connect sign-in.
Check your service does the same:

- session cookies with `SameSite=Lax`
- ID token signatures checked against the provider's public keys, with `RS256`
- only relative redirects after sign-in, so nobody can send a user to another site
- a `state` check on sign-out, against cross-site request forgery
- a page that explains a failed sign-in, instead of an error

## Sign in Defra staff with Entra ID

Use [`@defra/hapi-auth-oidc`](https://www.npmjs.com/package/@defra/hapi-auth-oidc). It handles the sign-in redirect,
the callback, and token refresh. It also signs in to Entra ID with a **federated credential**, a short-lived token from
AWS, instead of a client secret that you'd have to store and rotate.

### Before you start

- An Entra ID app registration for your service. Ask CCoE.
- A federated credential on that app registration, for each environment. See
  [Set up a federated credential](#set-up-a-federated-credential).

### Steps

1. Install the library:

   ```bash
   npm install @defra/hapi-auth-oidc
   ```

2. Add these settings to `src/config.js`, under `auth`:

   | Setting | What it is | Typical value |
   | --- | --- | --- |
   | `oidc.clientId` | The app registration's client ID | From CCoE |
   | `oidc.discoveryUri` | Entra ID's OpenID configuration address | `https://login.microsoftonline.com/<tenant>/v2.0/.well-known/openid-configuration` |
   | `oidc.loginCallbackUri` | The path Entra ID returns users to | `/auth/callback` |
   | `oidc.externalBaseUrl` | Your frontend's public address, to build the full callback address | Per environment |
   | `oidc.responseMode` | How the callback arrives | `form_post` when deployed, `query` locally |
   | `oidc.useHttp` | Allow HTTP for discovery | `false` when deployed |
   | `cookieOptions.password` | Encrypts the sign-in cookie | A [secret](configure-your-service.md#add-a-secret) |
   | `cookieOptions.isSecure` | HTTPS-only cookie | `true` when deployed |
   | `cookieOptions.isSameSite` | The cookie's `SameSite` value | `None` when deployed, because the callback comes from another site; `Lax` locally |
   | `federatedCredentials.audience` | The audience on your federated credential | Your choice. It must match Entra ID |
   | `federatedCredentials.enableMocking` | Skip federated sign-in locally | `true` locally only |

3. Register the plugin:

   ```javascript
   import { hapiAuthOidcPlugin, WebIdentityTokenProvider, MockProvider } from '@defra/hapi-auth-oidc'

   const { oidc, cookieOptions, federatedCredentials } = config.get('auth')

   const authProvider = federatedCredentials.enableMocking
     ? new MockProvider({})
     : new WebIdentityTokenProvider({ audience: federatedCredentials.audience })

   await server.register({
     plugin: hapiAuthOidcPlugin,
     options: {
       oidc: { ...oidc, scope: 'user.read', authProvider }, // add the scopes you need
       cookieOptions
     }
   })
   ```

4. Add a sign-in route. It sends the user to Entra ID:

   ```javascript
   { method: 'GET', path: '/auth/sign-in', options: { auth: false }, handler: (request, h) => request.login(h) }
   ```

   To send users back to the page they started on, store the referring path in the session first. Make sure it's
   relative, and never the callback path, which can only be processed once.

5. Add the callback route, for both `GET` (`query` locally) and `POST` (`form_post` when deployed). It completes
   sign-in and creates the user's session:

   ```javascript
   handler: async (request, h) => {
     const credentials = await request.callback(h) // { accessToken, refreshToken, expiresIn, claims }
     if (!credentials) throw Boom.unauthorized()
     const sessionId = randomUUID()
     await saveUserSession(request, sessionId, credentials) // store tokens and claims in your session cache
     request.sessionCookie.set({ sessionId })
     return h.redirect('/')
   }
   ```

   On the `POST` route, turn off CSRF protection (`plugins: { crumb: false }`) and accept
   `application/x-www-form-urlencoded`, because the request comes from Entra ID.

6. Save the session. `saveUserSession` turns what Entra ID returned into your own session, so the rest of your
   service never handles the raw callback:

   ```javascript
   export async function saveUserSession(request, sessionId, { accessToken, refreshToken, expiresIn, claims }) {
     const session = {
       id: claims.oid,
       displayName: claims.name,
       email: claims.email ?? claims.preferred_username,
       isAuthenticated: true,
       accessToken,
       refreshToken,
       expiresIn: expiresIn * 1000,
       expiresAt: new Date(Date.now() + expiresIn * 1000).toISOString()
     }
     await request.server.sessionCache.set(sessionId, session)
     return session
   }
   ```

7. Keep sessions valid. Access tokens expire, so check the token on each request with
   `request.ensureValidToken(session)`. It returns the current token, or a refreshed one with `refreshed: true`. The
   `validate` function of your `@hapi/cookie` strategy is a good place for it:

   ```javascript
   validate: async (request, { sessionId }) => {
     const session = sessionId && (await request.server.sessionCache.get(sessionId))
     if (!session?.isAuthenticated) {
       return { isValid: false }
     }
     try {
       const { token, refreshed } = await request.ensureValidToken(session)
       if (refreshed) {
         return { isValid: true, credentials: await saveUserSession(request, sessionId, token) }
       }
       return { isValid: true, credentials: session }
     } catch {
       // The refresh failed: sign the user out
       await request.server.sessionCache.drop(sessionId)
       request.sessionCookie.clear()
       return { isValid: false }
     }
   }
   ```

**Check it worked:** in `dev`, select sign in, sign in with your Defra account, and you're returned to your frontend
signed in. Leave the page open past the token's expiry, then select a link: you stay signed in.

For a complete working service, see [cdp-api-hub](https://github.com/DEFRA/cdp-api-hub). Every option is in the
[`@defra/hapi-auth-oidc` README](https://github.com/DEFRA/cdp-libraries/blob/main/packages/hapi-auth-oidc/README.md).

## Call Microsoft APIs without a secret

The same federated credential lets a service call Microsoft Graph or other Microsoft APIs, as itself, with no client
secret. Pass the token provider to Azure's `ClientAssertionCredential`:

```javascript
import { ClientAssertionCredential } from '@azure/identity'
import { Client } from '@microsoft/microsoft-graph-client'
import { TokenCredentialAuthenticationProvider } from '@microsoft/microsoft-graph-client/authProviders/azureTokenCredentials/index.js'

const credential = new ClientAssertionCredential(
  tenantId,
  clientId,
  () => authProvider.getCredentials() // the WebIdentityTokenProvider from step 3
)

const graph = Client.initWithMiddleware({
  authProvider: new TokenCredentialAuthenticationProvider(credential, {
    scopes: ['https://graph.microsoft.com/.default']
  })
})
```

With `NODE_USE_ENV_PROXY=1`, the default in current templates, calls to Microsoft go through the proxy automatically.
Wrap the client in a Hapi plugin, so it's created once at startup.
[`cdp-user-service-backend`](https://github.com/DEFRA/cdp-user-service-backend/blob/main/src/helpers/ms-graph.js) is a
working example.

## Set up a federated credential

A federated credential tells Entra ID to trust tokens that AWS issues for your service. Your service asks AWS for a
short-lived token, then gives it to Entra ID instead of a client secret. Entra ID checks the token's issuer, subject,
and audience match the credential, and returns an access token.

| | Client secret | Federated credential |
| --- | --- | --- |
| Lasts | Months or years | Minutes |
| Stored | Yes, as a secret | Nowhere |
| Rotation | Regularly, by hand | Not needed |
| If it leaks | Works until someone rotates it | Expires within minutes, and only works for your service |

Ask CCoE, through a ServiceNow change request, to add a federated credential to your app registration **for each
environment**, with these values:

| Field | Value |
| --- | --- |
| Scenario | `Other issuer` |
| Issuer | Your environment's issuer, from the table below. Your service also has it in `CDP_JWT_ISSUER` |
| Subject identifier type | `Explicit subject identifier` |
| Subject | `arn:aws:iam::<AWS_ACCOUNT>:role/<your-service>` |
| Audience | A value you choose. Use the same one in your service's configuration |

| Environment | Issuer | `AWS_ACCOUNT` |
| --- | --- | --- |
| `dev` | `https://a19dfab3-318a-47fa-8133-57c7670003c7.tokens.sts.global.api.aws` | `332499610595` |
| `test` | `https://a10fb1ec-c92d-425d-a063-ca5b89094843.tokens.sts.global.api.aws` | `756547862786` |
| `perf-test` | `https://a1eaece8-e6ff-4af3-9bc9-d01ac996ea79.tokens.sts.global.api.aws` | `120185944470` |
| `ext-test` | `https://a155c736-5fdd-4135-adcf-9bddf2ce038b.tokens.sts.global.api.aws` | `711387132227` |
| `prod` | `https://a14ef9ed-f39e-4e3d-8d6f-2b422a7833a2.tokens.sts.global.api.aws` | `409408189387` |

If the app registration already uses a client secret, ask CCoE to **keep the secret** until your service has switched.

### Services using Cognito federated credentials

Some services get their federated token from an AWS Cognito identity pool, using `CognitoTokenProvider`. That method
is deprecated but still supported, with no end date. To move to the method above, when it suits you:

1. Add a federated credential for the new method, as above. Keep the Cognito one: an app registration can hold both.
2. Replace `CognitoTokenProvider` with `WebIdentityTokenProvider` in your code.
3. Deploy to any non-production environment that has your Entra ID credential, and check sign-in and Microsoft API calls
   still work. Then deploy to `prod`.
4. Optionally, remove the Cognito credential, and ask the CDP team to remove the Cognito identity pool.

## If it doesn't work

| Symptom | Cause | Fix |
| --- | --- | --- |
| `AADSTS500011` | The audience is wrong, or the API isn't exposed in Entra ID | Check the audience matches the federated credential exactly |
| `invalid_client` | The client assertion is invalid, expired, or badly formed | Check the issuer and subject on the credential match the environment |
| `AADSTS7000215` | The assertion is malformed or wrongly signed | Check you pass the AWS token as the assertion, not a secret |
| Graph returns `401` or `403` | The `.default` scope is missing, or admin consent hasn't been granted | Use `https://graph.microsoft.com/.default`, and ask CCoE about consent |
| Works locally, fails when deployed | Calls to Microsoft or AWS aren't using the proxy | See [Call services outside CDP](call-services-outside-cdp.md#make-your-http-client-use-the-proxy) |
| Sign-in fails with a large response | The callback is too big for a URL | Use `responseMode: 'form_post'` |
| Users loop back to sign-in after the callback | The sign-in cookie isn't sent on the cross-site callback | Set `isSameSite: 'None'` and `isSecure: true` when deployed |
| Defra ID rejects the callback address | It isn't registered with Defra ID | Ask the Defra ID team to add it, including `localhost` for local development |

## Related

- [Call other CDP services](call-other-cdp-services.md): the same AWS tokens, used between CDP services
- [Use Redis](use-redis.md): where frontend sessions are stored

<!-- nav: generated by tools/build-nav.py; do not edit below -->

---

🧭 **Continue through the build guides.** Your next page:

| Section | Page | ⬅️ Previous | ➡️ Next |
| --- | :---: | --- | --- |
| Develop | 12 of 16 | [Send and receive messages](send-and-receive-messages.md) | **[Accept file uploads](accept-file-uploads.md)** |

📚 [Build guides](../README.md#build-guides) · 🏠 [Start here](../../README.md)
