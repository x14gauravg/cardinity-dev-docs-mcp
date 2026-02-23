---
title: Payment links
---

# Payment links

To create a payment link you have to create a new payment link object. You can retrieve individual payment links and update payment link parameters. Payment links are identified by a UUID.

## Payment Link Object

> Example: Payment link JSON

```
{
    "id": "b6aca927-0a13-4b0f-8d71-d3d140143216",
    "url": "https://checkout.cardinity.com/link/b6aca927-0a13-4b0f-8d71-d3d140143216",
    "amount": "1.00",
    "currency": "EUR",
    "country": "LT",
    "description": "My order description",
    "expiration_date": "2023-01-06T15:26:03.702Z",
    "multiple_use": true,
    "enabled": true
}
```

### Attributes

| Name | Type | Description |
| --- | --- | --- |
| **id** | UUID | ID of the payment link.  *Value assigned by Cardinity.* |
| **url** | string | URL of the payment link.  *Value assigned by Cardinity.* |
| **amount** | decimal | Amount charged shown in `#0.00` format. |
| **currency** | string | Three-letter ISO currency code representing the currency in which the charge was made. |
| **country** | string | Country of a customer provided by a merchant. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **description** | string | Payment description provided by a merchant. Maximum length 255 characters. |
| **expiration\_date** | datetime | Expiration date of the payment link as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone. |
| **multiple\_use** | boolean | Indicates whether the payment link can be used more than once |
| **enabled** | boolean | Indicates whether the payment link is enabled |

## Create new payment link

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\PaymentLink;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new PaymentLink\Create([
    'amount' => 50.00,
    'currency' => "USD",
    'description' => "Short description for the payment link",

    'country' => "LT", // ISO 3166-1 alpha-2 country code.
    'expiration_date' => "2023-01-06T15:26:03.702Z", //ISO 8601 datetime in UTC 
    'multiple_use' => true, //bool
]);

/** @type Cardinity\Method\PaymentLink\PaymentLink */
$result = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

PaymentLink paymentLink = new PaymentLink();
paymentLink.setAmount(new BigDecimal("1.00"));
paymentLink.setCurrency("EUR");
paymentLink.setDescription("Product description");

Result<PaymentLink> result = client.createPaymentLink(paymentLink);

if (result.isValid()) {
    PaymentLink paymentLink = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/paymentLinks \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{  
      "amount": "1.00",
      "currency": "EUR",
      "country": "LT",
      "description": "My order description"
    }
}'

# Response JSON
{
    "id": "b6aca927-0a13-4b0f-8d71-d3d140143216",
    "url": "https://checkout.cardinity.com/link/b6aca927-0a13-4b0f-8d71-d3d140143216",
    "amount": "1.00",
    "currency": "EUR",
    "country": "LT",
    "description": "My order description",
    "expiration_date": "2023-01-06T15:26:03.702Z",
    "multiple_use": false,
    "enabled": true
}
```

```
const Cardinity = require('cardinity-nodejs')
const PaymentLink = Cardinity.paymentLink()

const now = new Date()
const paymentLink = new PaymentLink({
  'amount': '50.00',
  'currency': 'EUR',
  'description': 'PAYMENT_LINK_DESCRIPTION',
  'country': 'LT',
  'expiration_date': new Date(now.setDate(now.getDate() + 7)),//Expires 1 week from now
  'multiple_use': true
})

if (paymentLink.errors) {
  // Deal with validation errors
} else {
  const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
  client.call(paymentLink).then(function(response){
    // Deal with response
  }).catch(function (error){
    // Deal with error
  });
}
```

To create a payment link you have to create a new payment object.

### HTTP Request

`POST https://api.cardinity.com/v1/paymentLinks`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount to charge. Only positive values are allowed. Format: `#0.00`, two decimal places precision is required. |
| **currency** | string | Yes | Three-letter ISO currency code representing the currency of the amount. |
| **description** | string | Yes | Payment description provided by a merchant. Maximum length 255 characters. |
| **country** | string | No | Country of a customer obtained via geolocation services or entered manually. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **expiration\_date** | datetime | No | Inclusive expiration date of the payment link as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone. Payment link will be valid for 7 days by default. |
| **multiple\_use** | boolean | No | Specifies whether the payment link can be used for multiple payments. Default value is `false`. |

### Response

Returns a [payment link object](#payment-link-object) with response code `201` if creating payment link was successful.

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

## Update existing payment link

To update a specific payment link you have to send a PATCH request providing an ID of a payment link.

```
curl --request PATCH https://api.cardinity.com/v1/paymentLinks/{PAYMENT_LINK_ID} \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{
    "enabled": false
}'
```

```
PaymentLinkUpdate paymentLinkUpdate = new PaymentLinkUpdate();
paymentLinkUpdate.setEnabled(false);

Result<PaymentLink> result = client.updatePaymentLink(existingPaymentLinkId, paymentLinkUpdate);

if (result.isValid()) {
    PaymentLink paymentLink = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
<?php

use Cardinity\Client;
use Cardinity\Method\PaymentLink;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new PaymentLink\Update(
    $payment_link_id,
    [
        'expiration_date' => "2023-01-06T15:26:03.702Z", //ISO 8601 datetime in UTC 
        'enabled' => true,  // true or false
    ]
);

/** @type Cardinity\Method\PaymentLink\PaymentLink */
$result = $client->call($method);

?>
```

```
const Cardinity = require('cardinity-nodejs')
const UpdatePaymentLink = Cardinity.updatePaymentLink()

const now = new Date()
const updatePaymentLink = new UpdatePaymentLink({
  'id': 'PAYMENT_LINK_UUID',
  'expiration_date': new Date(now.setDate(now.getDate() + 7)),//Expires 1 week from now
  'enabled': true
})

if (updatePaymentLink.errors) {
  // Deal with validation errors
} else {
  const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
  client.call(updatePaymentLink).then(function(response){
    // Deal with response
  }).catch(function (error){
    // Deal with error
  });
}
```

### HTTP Request

`PATCH https://api.cardinity.com/v1/paymentLinks/{PAYMENT_LINK_ID}`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **expiration\_date** | datetime | No | Inclusive expiration date of the payment link. Payment link will be valid for 7 days by default. |
| **enabled** | boolean | No | Specifies whether the payment link is enabled. |

### Response

Returns a [payment link object](#payment-link-object) with response code `200` if payment link was updated.

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `404`.

## Get existing payment link

To retrieve a specific payment link you have to send a GET request providing an ID of a payment link.

```
curl https://api.cardinity.com/v1/paymentLinks/{PAYMENT_LINK_ID} \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"
```

```
Result<PaymentLink> result = client.getPaymentLink(existingPaymentLinkId);

if (result.isValid()) {
    PaymentLink paymentLink = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
<?php

use Cardinity\Client;
use Cardinity\Method\PaymentLink;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new PaymentLink\Get($linkid);

/** @type Cardinity\Method\PaymentLink\PaymentLink */
$result = $client->call($method);

?>
```

```
const Cardinity = require('cardinity-nodejs')
const GetPaymentLink = Cardinity.getPaymentLink()

const getPaymentLink = new GetPaymentLink({
  'id': 'PAYMENT_LINK_UUID'
})

if (getPaymentLink.errors) {
  // Deal with validation errors
} else {
  const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
  client.call(getPaymentLink).then(function(response){
    // Deal with response
  }).catch(function (error){
    // Deal with error
  });
}
```

### HTTP Request

`GET https://api.cardinity.com/v1/paymentLinks/{PAYMENT_LINK_ID}`

### Response

Returns a [payment link object](#payment-link-object) with response code `200` if payment link was found.

Returns an [error object](#error-object-attributes) with response code `404` otherwise.

[PHP](#)
[Java](#)
[cURL](#)
[NodeJS](#)