---
title: Chargebacks
---

# Chargebacks

You can retrieve individual chargeback for a specific payment, a list of all chargebacks for a specific payment as well as all existing chargebacks of your processed payments. Chargebacks are identified by a UUID.

## Chargeback Object

> Example: Chargeback

```
{
  "id": "1be645ca-12e5-4b6e-86ab-a868435d9875",
  "amount": "0.50",
  "currency": "EUR",
  "type": "chargeback",
  "created": "2022-12-01T09:45:31Z",
  "live": false,
  "parent_id": "cb7afe8c-4ac5-449b-9574-c033256b8690",
  "status": "approved",
  "reason": "123: 456",
  "description": "First chargeback"
}
```

### Attributes

| Name | Type | Description |
| --- | --- | --- |
| **id** | UUID | ID of the chargeback. |
| **amount** | decimal | Amount charged shown in `#0.00` format. |
| **currency** | string | Three-letter ISO currency code representing the currency in which the charge was made. |
| **type** | string | Can only be: `chargeback`. |
| **created** | datetime | Chargeback creation time as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone. |
| **live** | boolean | Indicates whether chargeback was made in live or testing mode. |
| **parent\_id** | UUID | ID of the chargebacked payment. |
| **status** | string | Chargeback status. Can be one of the following: `approved` or `declined`. |
| **reason** | string | Chargeback reason (Only present if chargeback status is `approved`). Format is "`reason_code`: `reason_message`". |
| **description** | string | Chargeback description. |

## Get chargebacks of a payment

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Chargeback;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$limit = 10;
$method = new Chargeback\GetAll($limit, 'your-parent-payment-id');
/** @type Cardinity\Method\Chargeback\Chargeback */
$result = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<List<Chargeback>> result = client.getChargebacks(paymentId);

if (result.isValid()) {
    List<Chargeback> chargebacks = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/8f684056-5a8f-46ac-b02c-1133b63285a5/chargebacks \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
[
    {
        "id": "5dd5a227-85ba-4909-b50a-613b09799a65",
        "amount": "0.50",
        "currency": "EUR",
        "type": "chargeback",
        "created": "2022-12-01T14:51:01Z",
        "live": false,
        "parent_id": "8f684056-5a8f-46ac-b02c-1133b63285a5",
        "status": "approved",
        "reason": "123: 456",
        "description": "First chargeback"
    },
    ...
]
```

```
const Cardinity = require('cardinity-nodejs')
const GetChargeback = Cardinity.getChargeback()

const getChargeback = new GetChargeback({
    'payment_id': 'PAYMENT_UUID'
})

if (getChargeback.errors) {
    // Deal with validation errors
} else {
    const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
    client.call(getChargeback).then(function(response){
        // Deal with response
    }).catch(function (error){
        // Deal with error
    });
}
```

To retrieve all chargebacks for a specific payment you have to send GET request providing an ID of a payment.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/chargebacks`

### Response

Returns a list of [chargeback object](#chargeback-object) with all chargebacks that were found for specific payment. Response code: `200`.

## Get specific chargeback of a payment

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Chargeback;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Chargeback\Get(
    'parent_payment_id',
    'charegeback_id'
);
/** @type Cardinity\Method\Chargeback\Chargeback */
$result = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<Chargeback> result = client.getChargeback(paymentId, chargebackId);

if (result.isValid()) {
    Chargeback chargeback = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.comhttp:/v1/payments/8f684056-5a8f-46ac-b02c-1133b63285a5/chargebacks/5dd5a227-85ba-4909-b50a-613b09799a6a \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
{
    "id": "5dd5a227-85ba-4909-b50a-613b09799a65",
    "amount": "0.50",
    "currency": "EUR",
    "type": "chargeback",
    "created": "2022-12-01T14:51:01Z",
    "live": false,
    "parent_id": "8f684056-5a8f-46ac-b02c-1133b63285a5",
    "status": "approved",
    "reason": "123: 456",
    "description": "First chargeback"
}
```

```
const Cardinity = require('cardinity-nodejs')
const GetChargeback = Cardinity.getChargeback()

const getChargeback = new GetChargeback({
    'payment_id': 'PAYMENT_UUID',
    'chargeback_id': 'CHARGEBACK_UUID'
})

if (getChargeback.errors) {
    // Deal with validation errors
} else {
    const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
    client.call(getChargeback).then(function(response){
        // Deal with response
    }).catch(function (error){
        // Deal with error
    });
}
```

To retrieve all chargebacks for a specific payment you have to send GET request providing an ID of a payment and ID of a chargeback.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}/chargebacks/{CHARGEBACK_ID}`

### Response

Returns a [chargeback object](#chargeback-object) if chargeback was found. Response code: `200`.

Returns an [error object](#error-object-attributes) if chargeback was not found. Response code: `404`.

## Get all chargebacks

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Chargeback;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Chargeback\GetAll();
/** @type Cardinity\Method\Chargeback\Chargeback */
$result = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

int limit = 10;
Result<List<Chargeback>> result = client.getAllChargebacks(limit);

if (result.isValid()) {
    List<Chargeback> chargebacks = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/chargebacks \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
[
    {
        "id": "5dd5a227-85ba-4909-b50a-613b09799a65",
        "amount": "0.50",
        "currency": "EUR",
        "type": "chargeback",
        "created": "2022-12-01T14:51:01Z",
        "live": false,
        "parent_id": "8f684056-5a8f-46ac-b02c-1133b63285a5",
        "status": "approved",
        "reason": "123: 456",
        "description": "First chargeback"
    },
    ...
]
```

```
const Cardinity = require('cardinity-nodejs')
const GetChargeback = Cardinity.getChargeback()

const limit = 10
const getChargeback = new GetChargeback(limit)

if (getChargeback.errors) {
    // Deal with validation errors
} else {
    const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
    client.call(getChargeback).then(function (response) {
        // Deal with response
    }).catch(function (error) {
        // Deal with error
    });
}
```

To retrieve all chargebacks you have to send a GET request. An optional request parameter `limit` can be used to specify a number of last chargebacks to be returned (1-100). *Default*: 10 last chargebacks.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/chargebacks`

### Query Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| limit | 10 | Number of last chargebacks to be returned. |

### Response

Returns a list of [chargeback objects](#chargeback-object). Response code: `200`.

# Response / Error Codes

> In case of an error Cardinity API returns JSON structured like this:

```
{
    "type": "https://developers.cardinity.com/api/v1/#400",
    "title": "Validation Failed",
    "status": 400,
    "detail": "The content you've send contains 2 validation errors.",
    "errors": [
        {
            "field": "currency",
            "rejected": "EGR",
            "message": "invalid or unsupported currency"
        },
        {
            "field": "payment_instrument.exp_month",
            "rejected": 13,
            "message": "must be between 1 and 12"
        }
    ]
}
```

Cardinity uses [RFC 7231](https://tools.ietf.org/html/rfc7231) HTTP response codes to indicate success or failure of an API request.

Codes in the 2xx range indicate success, codes in the 4xx range indicate an error that resulted from the provided information (e.g. a required parameter was missing, a credit card was declined, etc.), and codes in the 5xx range indicate an error on Cardinity's end.

In case of an error, specific object is returned which contains detailed information about the error which occurred.

### Error Object Attributes

| Attribute | Description |
| --- | --- |
| type | URL to error's documentation page |
| title | Title of an error |
| status | HTTP response code |
| detail | Human readable information about the error |
| errors | *Optional*. In case of validation errors all the fields with incorrect information are returned. |

## Response Codes

| Code | Meaning |
| --- | --- |
| 200 | OK -- Indicates successful retrieval of a resource. Used only in response for GET method requests. |
| 201 | Created -- Successful creation of a resource (e.g. successful payment, refund, etc). Used in response for POST and PATCH method requests. |
| 202 | Accepted -- Payment was submitted to system, but is not yet complete. Either there is a need for you to provide additional information or there is a delay before final confirmation. |

## Error Codes

```
Base exception class for Cardinity client: Cardinity\Exception\Runtime
Catching this exception ensures that you handle all cardinity failure use cases.

Base class for API error response exceptions: Cardinity\Exception\Request

Methods:
* getErrors() returns list of errors occured
* getErrorsAsString() returns list of errors occured in string form
* getResult() returns object, the instance of ResultObjectInterface.

All classes

Class: Cardinity\Exception\ValidationFailed
HTTP status: 400

Class: Cardinity\Exception\Unauthorized
HTTP status: 401

Class: Cardinity\Exception\Declined
HTTP status: 402

Class: Cardinity\Exception\Forbidden
HTTP status: 403

Class: Cardinity\Exception\NotFound
HTTP status: 404

Class: Cardinity\Exception\MethodNotAllowed
HTTP status: 405

Class: Cardinity\Exception\NotAcceptable
HTTP status: 406

Class: Cardinity\Exception\InternalServerError
HTTP status: 500

Class: Cardinity\Exception\ServiceUnavailable
HTTP status: 503

Cardinity client exceptions

Request timed out: Cardinity\Exception\RequestTimeout

Before-request data validation failed: Cardinity\Exception\InvalidAttributeValue
Methods:
* getViolations() returns list of validation violations

Response mapping to result object failure: Cardinity\Exception\ResultObjectInterfacePropertyNotFound

Unexpected error: Cardinity\Exception\UnexpectedError
```

```
Call of CardinityClient methods may result in unchecked exception being thrown. 

Base exception class is CardinityException

There can be two types of exceptions thrown:

* ValidationException - validation of data passed to method has failed.
* CardinityClientException - network errors, internal client errors, etc.
```

```
Any error that may appear while calling the Cardinity API will be documented in the response
```

| Code | Meaning |
| --- | --- |
| 400 | Bad Request -- Your request contains field or business logic validation errors or provided JSON is malformed. |
| 401 | Unauthorized -- Your authorization information was missing or wrong. |
| 402 | Request Failed -- Your request was valid but it was declined. |
| 403 | Forbidden -- You do not have access to this resource. |
| 404 | Not Found -- The specified resource could not be found. |
| 405 | Method Not Allowed -- You tried to access a resource using an invalid HTTP method. |
| 406 | Not Acceptable -- Wrong Accept headers sent in the request. |
| 415 | Unsupported Media Type -- Wrong Content-Type headers sent in the request. |
| 500 | Internal Server Error -- We had a problem on our end. Try again later. |
| 503 | Service Unavailable -- We're temporarily off-line for maintenance. Please try again later. |
