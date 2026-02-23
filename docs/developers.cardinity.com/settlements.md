---
title: Settlements
---

# Settlements

To settle a payment you have to create a new settlement object. You can retrieve individual settlement for a specific payment. Settlements are identified by a UUID.

## Settlement Object

> Example: Approved Settlement

```
{  
   "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
   "amount": "0.50",
   "currency": "EUR",
   "type": "settlement",
   "created": "2015-01-16T09:05:27Z",
   "live": true,
   "parent_id": "f02862aa-5dcc-4637-9ddf-b9140c2b4b06",
   "status": "approved"
}
```

### Attributes

| Name | Type | Description |
| --- | --- | --- |
| **id** | UUID | ID of the settlement.  *Value assigned by Cardinity.* |
| **amount** | decimal | Amount settled shown in `#0.00` format. |
| **currency** | string | Three-letter ISO currency code representing the currency in which the settlement was made.  *Value assigned by Cardinity.* |
| **type** | string | Can only be: `settlement`. *Value assigned by Cardinity.* |
| **created** | datetime | Settlement creation time as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone.  *Value assigned by Cardinity.* |
| **live** | boolean | Indicates whether settlement was made in live or testing mode.  *Value assigned by Cardinity.* |
| **parent\_id** | UUID | ID of the settled payment.  *Value assigned by Cardinity.* |
| **status** | string | Settlement status. Can be one of the following: `approved` or `declined`. *Value assigned by Cardinity.* |
| **error** | string | Error message. Returned only if status is `declined`. Provides human readable information why a settlement failed. *Value assigned by Cardinity.* |
| **order\_id** | string | *Optional.* Order ID provided by a merchant in initial payment. Must be between 2 and 50 characters [A-Za-z0-9'.-].  *Value assigned by Cardinity.* |
| **description** | string | *Optional.* Settlement description provided by a merchant. Maximum length 255 characters. |

## Create new settlement

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\Settlement;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Settlement\Create(
    $payment->getId(),
    10.00,
    'my description'
);
/** @type Cardinity\Method\Settlement\Settlement */
$result = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Settlement settlement = new Settlement(new BigDecimal(10));
Result<Settlement> result = client.createSettlement(paymentId, settlement);

/** Request was valid and settlement was approved. */
if (result.isValid() && result.getItem().getStatus() == Settlement.Status.APPROVED) {
    settlement = result.getItem();
    // proceed with successful settlement flow
}

/** Request was valid but settlement was declined. */
else if (result.isValid()) {
     String declineReason = result.getItem().getError();
     // proceed with declined settlement flow
}

/** Request was invalid. */
else {
    CardinityError error = result.getCardinityError();
    // handle error
}
```

```
curl https://api.cardinity.com/v1/payments/90ebe1a8-ebaf-48c5-b654-19c8e6ae5368/settlements \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{
    "amount": "10.00",
    "description": "some description"
}'

# Response JSON
{
   "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
   "amount": "10.00",
   "currency": "EUR",
   "type": "settlement",
   "created": "2015-01-16T09:05:27Z",
   "live": false,
   "parent_id": "90ebe1a8-ebaf-48c5-b654-19c8e6ae5368",
   "status": "approved",
   "description": "some description"
}
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const Settlement = Cardinity.settlement()

const settle = new Settlement({
    "id": "PAYMENT_UUID",
    "amount": "50.00",
    "description": "optional description"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(settle).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To settle authorized payment you have to create a new settlement object providing Payment Id and amount to be settled. Only one settlement for a payment is allowed. You can not settle larger amount than it was authorized.

### HTTP Request

`POST https://api.cardinity.com/v1/payments/{PAYMENT_ID}/settlements`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount to be settled. Only positive values are allowed. Format: `#0.00`, two decimal places precision is required. |
| **description** | string | No | Settlement description provided by a merchant. Maximum length 255 characters. |

### Response

Returns a [settlement object](#settlement-object) if:

* Settlement succeeded - response code: `201`
* Settlement was declined - response code: `402`

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

If a Settlement was declined (status: `declined`) Settlement object contains error attribute explaining why this happened.

## Get existing settlement

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Settlement;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Settlement\Get(
    $payment->getId(),
    $settlement->getId()
);
/** @type Cardinity\Method\Settlement\Settlement */
$settlement = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<Settlement> result = client.getSettlement(paymentId, settlementId);

if (result.isValid()) {
    Settlement settlement = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/cb5e1c95-7685-4499-a2b1-ae0f28297b92/settlements/25e6f869-6675-4488-bd47-ccd298f74b3f \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const GetSettlement = Cardinity.getSettlement()

const settle = new GetSettlement({
    "id": "PAYMENT_UUID",
    "settlement_id": "SETTLEMENT_UUID"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(settle).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve a specific settlement you have to send GET request providing an ID of a payment and ID of a settlement.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/settlements/{SETTLEMENT_ID}`

### Response

Returns a [settlement object](#settlement-object) if settlement was found. Response code: `200`.

Returns an [error object](#error-object-attributes) if settlement was not found. Response code: `404`.

## Get all settlements

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Settlement;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Settlement\GetAll(
    $payment->getId()
);
$result = $client->call($method);
/** @type Cardinity\Method\Settlement\Settlement */
$settlement = $result[0];

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<List<Settlement>> result = client.getSettlements(paymentId);

if (result.isValid()) {
    List<Settlement> settlements = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/settlements/90ebe1a8-ebaf-48c5-b654-19c8e6ae5368/settlements \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
[  
   {
       "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
       "amount": "5.00",
       "currency": "EUR",
       "type": "settlement",
       "created": "2015-01-16T09:05:27Z",
       "live": false,
       "parent_id": "90ebe1a8-ebaf-48c5-b654-19c8e6ae5368",
       "status": "approved",
       "description": "some description"
   }
]
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const GetSettlement = Cardinity.getSettlement()

const settle = new GetSettlement({
    "id": "PAYMENT_UUID"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(settle).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve a settlement for a specific payment you have to send GET request providing a payment id.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/settlements`

### Response

Returns a list of [settlement objects](#settlement-object). Response code: `200`.
