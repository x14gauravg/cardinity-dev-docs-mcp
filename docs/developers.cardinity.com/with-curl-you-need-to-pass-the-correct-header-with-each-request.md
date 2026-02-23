---
title: With cURL, you need to pass the correct header with each request
---

# With cURL, you need to pass the correct header with each request

curl https://api.cardinity.com/v1/<endpoint> \
  -H "Content-Type: application/json" \
  -H 'Authorization: OAuth oauth_consumer_key="<your_consumer_key>", \
      oauth_signature_method="HMAC-SHA1", \
      oauth_timestamp="<timestamp>", \
      oauth_nonce="<unique_random_string>", \
      oauth_version="1.0", \
      oauth_signature="<computed_oauth_signature>"'
```

```
/**
* You don't have to bother about authentication.
* It is handled auto-magically behind the scenes.
* You just have to initialize the client object.
*/

const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const client = new Client('YOUR_CONSUMER_KEY','YOUR_CONSUMER_SECRET');
```

Cardinity uses OAuth 1.0 to authorize all API requests. 0-legged *(sometimes called 1-legged)* OAuth scheme is used. Picture below describes basics of an authorization flow using 0-legged OAuth.

To learn more about OAuth you can visit: [OAuth Bible](http://oauthbible.com), [The OAuth 1.0 Protocol](https://tools.ietf.org/html/rfc5849).

Cardinity expects for the OAuth details to be included in all API requests to the server in a header that looks like the following:

`Authorization: OAuth {OAUTH_DETAILS}`

You must replace {OAUTH\_DETAILS} with specific OAuth parameters as described below.

### OAuth Parameters

| Name | Description |
| --- | --- |
| oauth\_consumer\_key | Identifier string provided by Cardinity for use in OAuth 1.0 handshake. Equivalent to a username. |
| oauth\_signature\_method | Always `HMAC-SHA1`. |
| oauth\_timestamp | Timestamp when the request was generated. Timestamp is valid for 5 minutes. |
| oauth\_nonce | Uniquely generated random string. Recommended length 32 characters.  `Note: same value can not be used more than once.` |
| oauth\_version | Always `1.0`. |
| oauth\_signature | String made up of Request Method, URL and Parameters joined in a single string which is then encrypted against your Consumer Secret.  `Note: request body is not included in a signature string.` |
| oauth\_token | Can be omitted. Otherwise left blank. |

Remember â You can find your Consumer Key and Consumer Secret in Cardinity member's area.
