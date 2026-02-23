---
title: Refunds
---

# Refunds

To process a refund you have to create a new refund object. You can retrieve individual refund for a specific payment as well as a list of all refunds for a specific payment. Refunds are identified by a UUID.

## Refund Object

> Example: Approved Refund JSON

```
{  
   "id": "25e6f869-6675-4488-bd47-ccd298f74b3f",
   "amount": "0.50",
   "currency": "EUR",
   "type": "refund",
   "created": "2015-01-16T09:05:27Z",
   "live": false,
   "parent_id": "f02862aa-5dcc-4637-9ddf-b9140c2b4b06",
   "status": "approved"
}
```

### Attributes

| Name | Type | Description |
| --- | --- | --- |
| **id** | UUID | ID of the refund.  *Value assigned by Cardinity.* |
| **amount** | decimal | Amount refunded shown in `#0.00` format. |
| **currency** | string | Three-letter ISO currency code representing the currency in which the refund was made.  *Value assigned by Cardinity.* |
| **type** | string | Can only be: `refund`. *Value assigned by Cardinity.* |
| **created** | datetime | Refund creation time as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone.  *Value assigned by Cardinity.* |
| **live** | boolean | Indicates whether a refund was made in live or testing mode.  *Value assigned by Cardinity.* |
| **parent\_id** | UUID | ID of the refunded payment.  *Value assigned by Cardinity.* |
| **status** | string | Refund status. Can be one of the following: `approved`, `declined` or `processing`. *Value assigned by Cardinity.* |
| **error** | string | Error message. Returned only if status is `declined`. Provides human readable information why a refund failed. *Value assigned by Cardinity.* |
| **order\_id** | string | *Optional.* Order ID provided by a merchant in initial payment. Must be between 2 and 50 characters [A-Za-z0-9'.-].  *Value assigned by Cardinity.* |
| **description** | string | *Optional.* Refund description provided by a merchant. Maximum length 255 characters. |

## Create new refund

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\Refund;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Refund\Create(
    $payment->getId(),
    10.00,
    'my description'
);
/** @type Cardinity\Method\Refund\Refund */
$refund = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Refund refund = new Refund(new BigDecimal(10));
Result<Refund> result = client.createRefund(paymentId, refund);

/** Request was valid and refund was approved. */
if (result.isValid() && result.getItem().getStatus() == Refund.Status.APPROVED) {
    refund = result.getItem();
    // proceed with successful refund flow
}

/** Request was valid but refund was declined. */
else if (result.isValid()) {
     String declineReason = result.getItem().getError();
     // proceed with declined refund flow
}

/** Request was invalid. */
else {
    CardinityError error = result.getCardinityError();
    // handle error
}
```

```
curl https://api.cardinity.com/v1/payments/90ebe1a8-ebaf-48c5-b654-19c8e6ae5368/refunds \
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
   "type": "refund",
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
const Refund = Cardinity.refund()

const refund = new Refund({
    "amount": "50.00",
    "description": "some optional description",
    "id": 'PAYMENT_UUID',
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(refund).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To process a refund you have to create a new refund object providing Payment ID and amount to be refunded. Partial refunds can be made thus one payment might have more than one refund.

**Refunds are available for settled transactions only!**  
Make sure that the transaction being refunded was previously settled. Refunds of unsettled transactions will result in an error.  

### HTTP Request

`POST https://api.cardinity.com/v1/payments/{PAYMENT_ID}/refunds`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount to be refunded. Only positive values are allowed. Format: `#0.00`, two decimal places precision is required. |
| **description** | string | No | Refund description provided by a merchant. Maximum length 255 characters. |

### Response

Returns a [refund object](#refund-object) if:

* Refund succeeded - response code: `201`, status `approved`
* Refund submitted to system, awaiting success confirmation - response code: `202`, status `processing`
* Refund was declined - response code: `402`, status `declined`

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

```