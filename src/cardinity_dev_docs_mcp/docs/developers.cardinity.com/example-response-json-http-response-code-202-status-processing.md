---
title: Example Response JSON (HTTP response code: 202, status: processing)
---

# Example Response JSON (HTTP response code: 202, status: processing)
{
    "id": "9bf6ed75-c6de-41f0-998b-f859cc51e2b2",
    "amount": "0.50",
    "currency": "EUR",
    "type": "refund",
    "created": "2024-02-21T14:13:22.4Z",
    "live": false,
    "parent_id": "07ab51f4-98c3-43de-8dbb-be9c542afa65",
    "status": "processing",
    "description": "some description"
}
```

If a refund was marked as processing (status: `processing`) refund object is returned and the refund was successfully submitted to our system. Processing status means that our system is currently unable to finalize it and is waiting for confirmation. No further actions are needed. After at most 24 hours the refund will be updated with final status (either `approved` or `declined`)

If a refund was declined (status: `declined`) refund object contains error attribute explaining why this happened.

## Get existing refund

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Refund;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Refund\Get(
    $payment->getId(),
    $refund->getId()
);
/** @type Cardinity\Method\Refund\Refund */
$refund = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<Refund> result = client.getRefund(paymentId, refundId);

if (result.isValid()) {
    Refund refund = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/cb5e1c95-7685-4499-a2b1-ae0f28297b92/refunds/25e6f869-6675-4488-bd47-ccd298f74b3f \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const GetRefund = Cardinity.getRefund()

const refunds = new GetRefund({
    "id": "PAYMENT_UUID",
    "refund_id": "REFUND_UUID"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(refunds).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve a specific refund you have to send a GET request providing an ID of a payment and ID of a refund.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/refunds/{REFUND_ID}`

### Response

Returns a [refund object](#refund-object) if refund was found. Response code: `200`.

Returns an [error object](#error-object-attributes) if refund was not found. Response code: `404`.

## Get all refunds

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Refund;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Refund\GetAll(
    $payment->getId()
);
$result = $client->call($method);
/** @type Cardinity\Method\Refund\Refund */
$refund = $result[0];

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<List<Refund>> result = client.getRefunds(paymentId);

if (result.isValid()) {
    List<Refund> refunds = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/90ebe1a8-ebaf-48c5-b654-19c8e6ae5368/refunds \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
[  
   {
       "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
       "amount": "5.00",
       "currency": "EUR",
       "type": "refund",
       "created": "2015-01-16T09:05:27Z",
       "live": false,
       "parent_id": "90ebe1a8-ebaf-48c5-b654-19c8e6ae5368",
       "status": "approved",
       "description": "some description"
   },
   {  
       "id": "12e6f869-6675-4488-bd47-ccd298f55b3f",
       "amount": "1.00",
       "currency": "EUR",
       "type": "refund",
       "created": "2015-01-17T09:15:27Z",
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
const GetRefund = Cardinity.getRefund()

const refund = new GetRefund({
    "id": "PAYMENT_UUID"
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(refund).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve all refunds for a specific payment you have to send a GET request providing a payment id.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/refunds`

### Response

Returns a list of [refund objects](#refund-object). Response code: `200`.
