---
title: Hosted Payment Page
---

# Hosted Payment Page

All requests and responses must be signed and verified using HMAC-SHA256

* key - Project Secret
* message - String made up of request/response key-value pairs that are not empty, joined in a single string in ascending order, according to the key

Remember â You can find your Project ID and Project Secret in Cardinity member's area.

## Checkout HTTP Request

> Example Request

```
curl https://checkout.cardinity.com \
-H "Content-Type: application/json" \
-d '{
    "amount": "1.00",
    "cancel_url": "https://your-shop.com/payment-cancelled",
    "country": "LT",
    "email_address": "[email protected]",
    "language": "EN",
    "mobile_phone_number": "+37061111111",
    "currency": "EUR",
    "description": "some description",
    "order_id": "12345678",
    "project_id": "test_pr_123",
    "return_url": "https://your-shop.com/payment-complete",
    "signature": {your_signature}
}'
```

```
<?php

$amount = "0.50";
$cancel_url = "https://your-shop.com/payment-cancelled";
$country = "LT";
$emailAddress = "[email protected]";
$language = "EN";
$currency = "EUR";
$description = "Purchase Description";
$mobilePhoneNumber = "+37061111111";
$order_id = "123";
$return_url = "https://your-shop.com/payment-complete";

$project_id = "your-project-id";
$project_secret = "your-project-secret";

$attributes = [
    "amount" => $amount,
    "currency" => $currency,
    "country" => $country,
    "email_address" => $emailAddress,
    "language" => $language,
    "order_id" => $order_id,
    "description" => $description,
    "mobile_phone_number" => $mobilePhoneNumber,
    "project_id" => $project_id,
    "cancel_url" => $cancel_url,
    "return_url" => $return_url,
];

ksort($attributes);

$message = '';
foreach($attributes as $key => $value) {
    $message .= $key.$value;
}

$signature = hash_hmac('sha256', $message, $project_secret);

?>
```

```
try {
    Map<String, String> attributes = new HashMap<>();

    attributes.put("amount", "10.00");
    attributes.put("currency", "EUR");
    attributes.put("country", "LT");
    attributes.put("email_address", "[email protected]")
    attributes.put("language", "GB");
    attributes.put("mobile_phone_number", "+37061111111")
    attributes.put("order_id", "99999");
    attributes.put("project_id", projectId);
    attributes.put("return_url", returnUrl);

    String message = attributes.entrySet().stream()
        .sorted(Map.Entry.comparingByKey())
        .map(e -> e.getKey() + e.getValue())
        .collect(Collectors.joining(""));

    Mac hasher = Mac.getInstance("HmacSHA256");
    hasher.init(new SecretKeySpec(projectSecret.getBytes(), "HmacSHA256"));

    byte[] hash = hasher.doFinal(message.getBytes());

    String signature = DatatypeConverter.printHexBinary(hash).toLowerCase();
} catch (NoSuchAlgorithmException e) {
} catch (InvalidKeyException e) {
}
```

```
var sha256 = require('js-sha256');
var amount = "0.50"
var cancel_url = "https://your-shop.com/payment-cancelled"
var currency = "EUR"
var country = "LT"
var email_address = "[email protected]"
var language = "EN"
var mobile_phone_number = "+37061111111"
var description = "Purchase Description"
var order_id = "123"
var return_url = "https://your-shop.com/payment-complete"

var project_id = "your-project-id"
var project_secret = "your-project-secret"

var attributes = {
    return_url: return_url,
    amount: amount,
    cancel_url: cancel_url,
    country: country,
    email_address: email_address,
    language: language,
    mobile_phone_number: mobile_phone_number,
    currency: currency,
    description: description,
    order_id: order_id,
    project_id: project_id,
}

var keys = [], k, i, message = ''
for (k in attributes) {
    if (attributes.hasOwnProperty(k)) {
        keys.push(k);
    }
}
keys.sort();
for (i = 0; i < keys.length; i++) {
    message += keys[i] + attributes[keys[i]];
}
var signature = sha256.hmac(project_secret, message);
```

> Example Request Form

```
<html>
   <head>
      <title>Request Example | Hosted Payment Page</title>
   </head>
   <body onload="document.forms['checkout'].submit()">
      <form name="checkout" method="POST" action="https://checkout.cardinity.com">
          <button type=submit>Click Here</button>
          <input type="hidden" name="amount" value="{amount}" />
          <input type="hidden" name="cancel_url" value="{cancel_url}" />
          <input type="hidden" name="country" value="{country}" />
          <input type="hidden" name="language" value="{language}" />
          <input type="hidden" name="email_address" value="{email_address}" />
          <input type="hidden" name="mobile_phone_number" value="{mobile_phone_number}" />
          <input type="hidden" name="currency" value="{currency}" />
          <input type="hidden" name="description" value="{description}" />
          <input type="hidden" name="order_id" value="{order_id}" />
          <input type="hidden" name="project_id" value="{project_id}" />
          <input type="hidden" name="return_url" value="{return_url}" />
          <input type="hidden" name="signature" value="{signature}" />
      </form>
   </body>
</html>
```

`POST https://checkout.cardinity.com`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount to charge. Only positive values are allowed. Format: `#0.00`, two decimal places precision is required. |
| **cancel\_url** | string | No | URL to which customer is redirected upon canceling payment flow. Must be valid url address up to 500 characters. Make sure to use a public address - for local development, we suggest using [`ngrok`](https://ngrok.com/). |
| **country** | string | Yes | Country of a customer obtained via geolocation services or entered manually. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **language** | string | No | Optional parameter for setting hosted payment page language. Could be obtained via geolocation services or entered manually. Should meet [ISO 639-1](https://www.iso.org/obp/ui/#search) two-letter code requirements. |
| **currency** | string | Yes | Three-letter ISO currency code representing the currency of the amount. |
| **email\_address** | string | Yes for Visa cards 1 | Email address of the cardholder. Max length 254 characters. |
| **mobile\_phone\_number** | string | Yes for Visa cards 1 | Mobile phone number provided by the cardholder. Max length 20 characters. |
| **description** | string | No | Payment description provided by a merchant. Maximum length 255 characters. |
| **order\_id** | string | Yes | Order ID provided by a merchant. Must be between 2 and 50 characters [A-Za-z0-9'.-]. |
| **project\_id** | string | Yes | Project ID provided by Cardinity. |
| **return\_url** | string | Yes | URL to which customer is redirected upon completing payment flow. Must be valid url address up to 500 characters. Make sure to use a public address - for local development, we suggest using [`ngrok`](https://ngrok.com/). |
| **signature** | string | Yes | String made up of request parameters joined in a single string in ascending order, according to the key which is then encrypted via [HMAC-SHA256](https://en.wikipedia.org/wiki/HMAC) using your Project Secret. |

1 At least one parameter - email or a phone number - is required for Visa transactions.

### Signature calculation

**All requests and responses must be signed and verified using HMAC-SHA256.**

The signature is a string made up of request parameters joined in a single string in ascending order, according to the key.
The string is then encrypted via HMAC-SHA256 using your Project Secret.

Please note that the signature should include all non-empty key-value pairs that are used in the POST request.

## Checkout HTTP Response

> Example Response

```
<?php

$message = '';
ksort($_POST);

foreach($_POST as $key => $value) {
    if ($key == 'signature') continue;
    $message .= $key.$value;
}

$signature = hash_hmac('sha256', $message, $projectSecret);

if ($signature == $_POST['signature']) {
    // Response valid
} else {
    // Response invalid or changed
}

?>
```

```
var sha256 = require('js-sha256');
var project_secret = "your-project-secret"
var keys = [], k, i, message = ''
for (k in request.body) {
    if (request.body.hasOwnProperty(k)) {
        keys.push(k)
    }
}
keys.sort();
for (i = 0; i < keys.length; i++) {
    if(keys[i] == 'signature') continue
    message += keys[i] + request.body[keys[i]]
}
var signature = sha256.hmac(project_secret, message);

if(signature == request.body.signature) {
    // Response valid
} else {
    // Response invalid or changed
}
```

### Response Attributes for `return_url`

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount shown in `#0.00` format. |
| **country** | string | Yes | Country of a customer provided by a merchant. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **created** | datetime | Yes | Payment creation time as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone. |
| **currency** | string | Yes | Three-letter ISO currency code representing the currency in which the charge was made. |
| **description** | string | No | Payment description provided by a merchant. |
| **error** | string | No | Error message. Returned only if status is `declined`. |
| **id** | UUID | Yes | ID of the payment. |
| **live** | boolean | Yes | Indicates whether a payment was made in live or testing mode. |
| **order\_id** | string | Yes | Order ID provided by a merchant. |
| **payment\_method** | string | Yes | Can be `card` only. |
| **project\_id** | string | Yes | Project ID provided by a merchant. |
| **signature** | string | Yes | String made up of response parameters joined in a single string in ascending order, according to the key which is then encrypted via [HMAC-SHA256](https://en.wikipedia.org/wiki/HMAC) using your Project Secret. |
| **status** | string | Yes | Payment status. |
| **type** | string | Yes | Payment type. |

### Response Attributes for `cancel_url`

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **order\_id** | string | Yes | Order ID provided by a merchant. |
| **project\_id** | string | Yes | Project ID provided by a merchant. |
| **signature** | string | Yes | String made up of response parameters joined in a single string in ascending order, according to the key which is then encrypted via [HMAC-SHA256](https://en.wikipedia.org/wiki/HMAC) using your Project Secret. |
