---
title: Voids
---

# Voids

To void an authorized payment you have to create a new void object. You can retrieve individual void for a specific payment. Voids are identified by a UUID.

## Void Object

> Example: Approved Void

```
{  
   "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
   "type": "void",
   "created": "2015-01-16T09:05:27Z",
   "live": true,
   "parent_id": "f02862aa-5dcc-4637-9ddf-b9140c2b4b06",
   "status": "approved"
}
```

### Attributes

| Name | Type | Description |
| --- | --- | --- |
| **id** | UUID | ID of the void.  *Value assigned by Cardinity.* |
| **type** | string | Can only be: `void`. *Value assigned by Cardinity.* |
| **created** | datetime | Void creation time as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone.  *Value assigned by Cardinity.* |
| **live** | boolean | Indicates whether void was made in live or testing mode.  *Value assigned by Cardinity.* |
| **parent\_id** | UUID | ID of the voided payment.  *Value assigned by Cardinity.* |
| **status** | string | Void status. Can be one of the following: `approved` or `declined`. *Value assigned by Cardinity.* |
| **error** | string | Error message. Returned only if status is `declined`. Provides human readable information why a void failed. *Value assigned by Cardinity.* |
| **order\_id** | string | *Optional.* Order ID provided by a merchant in initial payment. Must be between 2 and 50 characters [A-Za-z0-9'.-].  *Value assigned by Cardinity.* |
| **description** | string | *Optional.* Void description provided by a merchant. Maximum length: 255 characters. |

## Create new void

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\VoidPayment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new VoidPayment\Create(
    $payment->getId(),
    'my description'
);
/** @type Cardinity\Method\VoidPayment\VoidPayment */
$result = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<Void> result = client.createVoid(paymentId, new Void());

/** Request was valid and void was approved. */
if (result.isValid() && result.getItem().getStatus() == Void.Status.APPROVED) {
    Void voidPayment = result.getItem();
    // proceed with successful void flow
}

/** Request was valid but void was declined. */
else if (result.isValid()) {
     String declineReason = result.getItem().getError();
     // proceed with declined void flow
}

/** Request was invalid. */
else {
    CardinityError error = result.getCardinityError();
    // handle error
}
```

```
curl https://api.cardinity.com/v1/payments/90ebe1a8-ebaf-48c5-b654-19c8e6ae5368/voids \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{
    "description": "some description"
}'

# Response JSON
{
   "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
   "type": "void",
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
const Voids = Cardinity.voids()

const voids = new Voids({
    "id": "PAYMENT_UUID",
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(voids).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To void an authorized payment you have to create a new void object providing Payment Id.

**Voids are available for authorizations only!**  
Make sure that the transaction being voided was not previously settled. Voids of settled transactions will result in an error.  

### HTTP Request

`POST https://api.cardinity.com/v1/payments/{PAYMENT_ID}/voids`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **description** | string | No | Void description provided by a merchant. Maximum length: 255 characters. |

### Response

Returns a [void object](#void-object) if:

* Void succeeded - response code: `201`
* Void was declined - response code: `402`

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

If a void was declined (status: `declined`) Void object contains error attribute explaining why this happened.

## Get existing void

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\VoidPayment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new VoidPayment\Get(
    $payment->getId(),
    $void->getId()
);
/** @type Cardinity\Method\VoidPayment\VoidPayment */
$void = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<Void> result = client.getVoid(paymentId, voidId);

if (result.isValid()) {
    Void voidPayment = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/cb5e1c95-7685-4499-a2b1-ae0f28297b92/voids/25e6f869-6675-4488-bd47-ccd298f74b3f \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const GetVoids = Cardinity.getVoids();

const voids = new GetVoids({
    "id": "PAYMENT_UUID",
    "void_id": "VOID_UUID"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(voids).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve a specific void you have to send GET request providing an ID of a payment and ID of a void.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/voids/{VOID_ID}`

### Response

Returns a [void object](#settlement-object) if void was found. Response code: `200`.

Returns an [error object](#error-object-attributes) if void was not found. Response code: `404`.

## Get all voids

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\VoidPayment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new VoidPayment\GetAll(
    $payment->getId()
);
$result = $client->call($method);
/** @type Cardinity\Method\VoidPayment\VoidPayment */
$void = $result[0];

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<List<Void>> result = client.getVoids(paymentId);

if (result.isValid()) {
    List<Void> voids = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/90ebe1a8-ebaf-48c5-b654-19c8e6ae5368/voids \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
[  
   {
       "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
       "type": "void",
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
const GetVoids = Cardinity.getVoids();

const voids = new GetVoids({
    "id": "PAYMENT_UUID"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(voids).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve a void for a specific payment you have to send GET request providing payment id.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/voids`

### Response

Returns a list of [void objects](#void-object). Response code: `200`.
