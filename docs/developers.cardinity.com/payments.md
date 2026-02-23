---
title: Payments
---

# Payments

To process a payment you have to create a new payment object. You can retrieve individual payments as well as a list of all payments. Payments are identified by a UUID.

## Payment Object

> Example: Approved Payment JSON

```
{
    "id": "90095d47-11bb-468b-8764-fd4fbb49a9f9",
    "amount": "15.00",
    "currency": "EUR",
    "created": "2014-12-19T11:52:53Z",
    "type": "authorization",
    "live": false,
    "status": "approved",
    "order_id": "123456",
    "description": "some description",
    "country": "LT",
    "payment_method": "card",
    "payment_instrument": {
        "card_brand": "Visa",
        "pan": "0026",
        "exp_year": 2021,
        "exp_month": 12,
        "holder": "Mike Dough"
    }
}
```

> Example: Pending Payment JSON

```
{
    "id": "8e037fbb-fe5b-4781-b109-b3e93d5f2c0d",
    "amount": "20.00",
    "currency": "EUR",
    "created": "2014-12-17T09:43:31Z",
    "type": "authorization",
    "live": false,
    "status": "pending",
    "order_id": "1234567",
    "description": "some description",
    "country": "LT",
    "payment_method": "card",
    "payment_instrument": {
        "card_brand": "Visa",
        "pan": "4447",
        "exp_year": 2017,
        "exp_month": 5,
        "holder": "John Smith"
    },
    "threeds2_data": {
        "acs_url": "https://authorization.url/auth",
        "creq": "eJxdUl1vwj......."
    }
}
```

> Example Declined Payment JSON

```
{
    "id": "3c4e8dcf-4e3e-4df0-9acb-622868c6c67b",
    "amount": "150.00",
    "currency": "EUR",
    "created": "2015-01-07T12:23:11.569Z",
    "type": "authorization",
    "live": false,
    "status": "declined",
    "error": "3000: Rejected by issuer",
    "threeds_status_reason": "01: Card authentication failed",
    "merchant_advice_code": "03: Do not try again",
    "country": "LT",
    "order_id": "12345678",
    "description": "some description",
    "payment_method": "card",
    "payment_instrument": {
        "card_brand": "Visa",
        "pan": "0067",
        "exp_year": 2021,
        "exp_month": 11,
        "holder": "Mike Dough"
    }
}
```

### Attributes

| Name | Type | Description |
| --- | --- | --- |
| **id** | UUID | ID of the payment.  *Value assigned by Cardinity.* |
| **amount** | decimal | Amount charged shown in `#0.00` format. |
| **currency** | string | Three-letter ISO currency code representing the currency in which the charge was made. |
| **created** | datetime | Payment creation time as defined in [RFC 3339 Section 5.6](https://tools.ietf.org/html/rfc3339#section-5.6). UTC timezone.  *Value assigned by Cardinity.* |
| **type** | string | Payment type. Can be one of the following: `authorization`, `purchase`.  *Value assigned by Cardinity.* |
| **live** | boolean | Indicates whether a payment was made in live or testing mode.  *Value assigned by Cardinity.* |
| **settle** | boolean | *Optional.* Default: `true`. Used to indicate a transaction type while creating a payment: `true` - purchase, `false` - authorization. |
| **status** | string | Payment status. Can be one of the following: `pending`, `approved`, `declined`.  *Value assigned by Cardinity.* |
| **error** | string | Error message. Returned only if status is `declined`. Provides human readable information why the payment failed. *Value assigned by Cardinity.* |
| **threeds\_status\_reason** | string | 3D-Secure status reason message. Returned when transaction is processed with 3D-Secure and when issuing bank provides this value. |
| **merchant\_advice\_code** | string | Merchant advice code for a transaction. Provides information about transaction or the reason why transaction was declined.  *Value assigned by Cardinity.* |
| **order\_id** | string | *Optional.* Order ID provided by a merchant. Must be between 2 and 50 characters [A-Za-z0-9'.-]. |
| **description** | string | Payment description provided by a merchant. Maximum length 255 characters. |
| **country** | string | Country of a customer provided by a merchant. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **payment\_method** | string | Can be one the following: `card`, `recurring`. |
| **payment\_instrument** | object | Payment instrument representing earlier described payment\_method. Can be one of the following: `card` or `recurring`. See object descriptions [below](#payment-instrument-card). |
| **threeds2\_data** | object | Used in 3D Secure V2 flow to provide and return authorization information. See object description for sending data [below](#3ds2-data). In case additional payment authorization is needed (i.e. payment status is pending) object is used as described [here](#3ds-v2). |
| **cres** | string | Used in 3D Secure V2 flow to provide challenge response value (PATCH verb) once customer completes authorization process. |

### Payment Instrument - card

| Name | Type | Description |
| --- | --- | --- |
| **brand** | string | Card brand. *Value assigned by Cardinity.* |
| **pan** | string | Card number. When creating a payment provide full card number. However while retrieving an existing payments only last 4 digits are returned. |
| **exp\_year** | integer | Expiration year. 4 digits, e.g. 2021. |
| **exp\_month** | integer | Expiration month, e.g. 9. |
| **cvc** | string | Card security code. Only used when creating a payment. |
| **holder** | string | Card holder's name. Max length 32 characters. |

### Payment Instrument - recurring

| Name | Type | Description |
| --- | --- | --- |
| **payment\_id** | UUID | ID of the approved payment in the past. Same card data will be used to create a new payment. |

## Create new payment

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\Payment;
use Cardinity\Exception;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET', 
]);

$method = new Payment\Create([
    'amount' => 50.00,
    'currency' => 'EUR',
    'settle' => false,
    'description' => 'some description',
    'order_id' => '12345678',
    'country' => 'LT',
    'payment_method' => Payment\Create::CARD,
    'payment_instrument' => [
        'pan' => '4111111111111111',
        'exp_year' => 2021,
        'exp_month' => 12,
        'cvc' => '456',
        'holder' => 'Mike Dough'
    ],
    'threeds2_data' =>  [
        "notification_url" => "your_url_for_handling_callback", 
        "browser_info" => [
            "accept_header" => "text/html",
            "browser_language" => "en-US",
            "screen_width" => 600,
            "screen_height" => 400,
            'challenge_window_size' => "600x400",
            "user_agent" => "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:21.0) Gecko/20100101 Firefox/21.0",
            "color_depth" => 24,
            "time_zone" => -60
        ],
    ],
]);

/**
* In case payment could not be processed exception will be thrown.
* In this example only Declined and ValidationFailed exceptions are handled. However there is more of them.
* See Error Codes section for detailed list.
*/
try {
    /** @type Cardinity\Method\Payment\Payment */
    $payment = $client->call($method);
    $status = $payment->getStatus();

    if ($status == 'approved') {
      // Payment is approved
    } elseif ($status == 'pending') {
      // get data required to finalize payment
      $creq = $payment->getThreeds2Data()->getCreq();
      $paymentId = $payment->getId();
      // finalize process should be done here.
    }
} catch (Exception\Declined $exception) {
    /** @type Cardinity\Method\Payment\Payment */
    $payment = $exception->getResult();
    $status = $payment->getStatus(); // value will be 'declined'
    $errors = $exception->getErrors(); // list of errors occurred
} catch (Exception\ValidationFailed $exception) {
    /** @type Cardinity\Method\Payment\Payment */
    $payment = $exception->getResult();
    $status = $payment->getStatus(); // value will be 'declined'
    $errors = $exception->getErrors(); // list of errors occurred
}

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Payment payment = new Payment();
payment.setAmount(new BigDecimal(10));
payment.setCurrency("EUR");
payment.setCountry("LT");
payment.setPaymentMethod(Payment.Method.CARD);
Card card = new Card();
card.setPan("4111111111111111");
card.setCvc(123);
card.setExpYear(2021);
card.setExpMonth(1);
card.setHolder("John Doe");
payment.setPaymentInstrument(card);

// Set threeds2Data to enable 3D Secure V2 flow
Threeds2Data threeds2Data = new Threeds2Data();
// Populate threeds2Data object with available data
payment.setThreeds2Data(threeds2Data);

Result<Payment> result = client.createPayment(payment);

/** Request was valid and payment was approved. */
if (result.isValid() && result.getItem().getStatus() == Payment.Status.APPROVED) {
    UUID paymentId = result.getItem().getId();
    // proceed with successful payment flow
}

/** Request was valid but payment requires additional authentication. */
else if (result.isValid() && result.getItem().getStatus() == Payment.Status.PENDING) {
    UUID paymentId = result.getItem().getId();
    String acsURL = result.getItem().getThreeds2AuthorizationInformation().getAcsUrl();
    String challengeRequest = result.getItem().getThreeds2AuthorizationInformation().getCReq();
    // redirect customer to ACS server for 3D Secure authentication
}

/** Request was valid but payment was declined. */
else if (result.isValid()) {
    String declineReason = result.getItem().getError();
    // proceed with declined payment flow
}

/** Request was invalid. Possible reasons: wrong credentials, unsupported currency, suspended account, etc. */
else {
    CardinityError error = result.getCardinityError();
    // log error details for debugging
    // proceed with error handling flow
}
```

```
curl https://api.cardinity.com/v1/payments \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{
    "amount": "50.00",
    "currency": "EUR",
    "settle": false,
    "description": "some description",
    "order_id": "12345678",
    "country": "LT",
    "payment_method": "card",
    "payment_instrument": {
        "pan": "4111111111111111",
        "exp_year": 2021,
        "exp_month": 11,
        "cvc": "999",
        "holder": "Mike Dough"
    },
    "threeds2_data": {
        "notification_url": "https://www.myonlineshop.com/callback/3dsv2",
        "browser_info": {
            "accept_header": "text/html",
            "browser_language": "en-US",
            "screen_width": 1920,
            "screen_height": 1040,
            "challenge_window_size": "full-screen",
            "user_agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:21.0) Gecko/20100101 Firefox/21.0",
            "color_depth": 24,
            "time_zone": -60
        }
    }
}'

# Response JSON
{
    "id": "90095d47-11bb-468b-8764-fd4fbb49a9f9",
    "amount": "50.00",
    "currency": "EUR",
    "created": "2014-12-19T11:52:53Z",
    "type": "authorization",
    "live": false,
    "status": "approved",
    "order_id": "12345678",
    "description": "some description",
    "country": "LT",
    "payment_method": "card",
    "payment_instrument": {
        "card_brand": "Visa",
        "pan": "1111",
        "exp_year": 2021,
        "exp_month": 11,
        "holder": "Mike Dough"
    }
}
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const Payment = Cardinity.payment()

const purchase = new Payment({
    'amount': '50.00',
    'currency': 'EUR',
    'settle': true,
    'description': 'Payment from NodeJS',
    'order_id': 'NodeJS1',
    'country': 'LT',
    'payment_method': 'card',
    'payment_instrument': {
        'pan': '5555555555554444',
        'exp_year': 2022,
        'exp_month': 2,
        'cvc': '222',
        'holder': 'John Doe',
    },
    'threeds2_data': {
        'notification_url': 'https://www.myonlineshop.com/callback/3dsv2',
        'browser_info': {
            'accept_header': 'text/html',
            'browser_language': 'en-US',
            'screen_width': 1920,
            'screen_height': 1040,
            'challenge_window_size': '500x600',
            'user_agent': 'Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:21.0) Gecko/20100101 Firefox/21.0',
            'color_depth': 24,
            'time_zone': -60,
            'ip_address': '192.168.0.1',
            'javascript_enabled': true,
            'java_enabled': false
        }
    }
});
// check if there is any data validation errors.
if (purchase.errors) {
    // show errors or print errors to logs here.
} else {
    const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
    client.call(purchase).then(function(response){
        if (response.status == 'approved') {
            // handle approved payment
        } else if (response.status == 'pending') {
            res.setHeader('Content-Type', 'text/html');
            form = '<html><head>'+
                '<title>3-D Secure Example</title>'+
                '<script type="text/javascript">'+
                +'function OnLoadEvent(){'+
                    // Make the form post as soon as it has been loaded.
                    +'document.ThreeDForm.submit();'+
                +'}'+
                '</script>'+
                '</head>'+
                '<body onload="OnLoadEvent();">'+
                '<form name="ThreeDForm" method="POST" action="'+ response.threeds2_data.acs_url +'">'+
                    '<button type=submit>Click Here</button>'+
                    '<input name="creq" value="'+ response.threeds2_data.creq +'" />' +
                    '<input type="hidden" name="threeDSSessionData" value="'+ 
                        response.id +'" />'+
                '</form>'+
                '</body></html>';
            res.end(form);
        } else {
            res.setHeader('Content-Type', 'text/plain')
            res.end(JSON.stringify(response, null, 2))
        }
    }).catch(function(error){
        // Deal with error
    });
}
```

To process a payment you have to create a new payment object. If your API Consumer Key key is in a test mode the supplied card won't be charged, though everything else will occur as if in a live mode.

**Use authorize (settle: false) only if you want to have a delayed settlement of funds!**

**Do you know the difference between purchase and authorization?**  
Authorization just reserves particular amount of money in cardholder's account. Then it must be settled by you within 7 days and only then money will reach your account. Purchase does both of these actions at the same time. This behaviour is controlled by a settle attribute of a payment object (by default it's true - purchase).  

### HTTP Request

`POST https://api.cardinity.com/v1/payments`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount to charge. Only positive values are allowed. Format: `#0.00`, two decimal places precision is required. Value of `0.00` is only allowed if `settle` parameter is set to `false` |
| **currency** | string | Yes | Three-letter ISO currency code representing the currency of the amount. |
| **settle** | boolean | No | Default: `true`. Indicates payment type: `true` - purchase, `false` - authorization. Purchase encapsulates authorization and settlement steps in one action. |
| **order\_id** | string | No | Order ID provided by a merchant. Must be between 2 and 50 characters [A-Za-z0-9'.-]. |
| **description** | string | No | Payment description provided by a merchant. Maximum length 255 characters. |
| **country** | string | Yes | Country of a customer obtained via geolocation services or entered manually. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **payment\_method** | string | Yes | Can only be: `card`. |
| **payment\_instrument** | object | Yes | Payment instrument representing earlier described payment\_method. For now only `card` is supported. See object description below. |
| **threeds2\_data** | object | No | Data required for [3DS V2 Authentication](#3d-secure-program). Check the table below for required and optional parameters for the 3DS V2 flow. |
| **statement\_descriptor\_suffix** | string | No | Optional text that will be displayed in the bank statement. |

### Payment Instrument - card

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **pan** | string | Yes | Card number. |
| **exp\_year** | integer | Yes | Expiration year. 4 digits. |
| **exp\_month** | integer | Yes | Expiration month. |
| **cvc** | string | Yes | Card security code. |
| **holder** | string | Yes | Card holder's name. Max length 32 characters. |

### 3DS V2 Data

This information is used for 3D-Secure authorization. **Only `notification_url` and `browser_info` fields are required.**
Other fields will be used by card issuing bank to determine whether the transaction qualifies for frictionless flow.
Cardinity recommends filling as much of the available parameters as possible, to ensure maximum possibility of frictionless transaction flow.
Bear in mind that the transaction eligibility for frictionless flow is determined by the card issuing bank.

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **notification\_url** | string | Yes | Fully qualified URL to a location where 3D Secure challenge response will be sent. URL data must be encoded. Make sure to use a public address - for local development, we suggest using [`ngrok`](https://ngrok.com/). Max length 256 characters. |
| **browser\_info** | object | Yes | Client browser settings, that will be used during 3DS V2 Authentication. |
| **billing\_address** | object | No | Billing address of the cardholder. |
| **delivery\_address** | object | No | Delivery address of the purchased product. |
| **cardholder\_info** | object | No | Additional information about the cardholder. |

### 3DS V2 Browser Info Data

> Example browser\_info object

```
"threeds2_data": {
    ...,
    "browser_info": {
      "accept_header": "text/html",
      "browser_language": "en-US",
      "screen_width": 1920,
      "screen_height": 1040,
      "challenge_window_size": "500x600",
      "user_agent": "Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:21.0) Gecko/20100101 Firefox/21.0",
      "color_depth": 24,
      "time_zone": -60,
      "ip_address": "216.58.207.35",
      "javascript_enabled": true,
      "java_enabled": true
    },
    ...
}
```

This information is required for displaying the 3D-Secure challenge for the cardholder.

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **accept\_header** | string | Yes | HTTP accept header sent from the cardholder's browser. |
| **browser\_language** | string | Yes | The cardholder's browser language as defined in [IETF BCP 47](https://tools.ietf.org/html/bcp47). Returned from [`navigator.language`](https://developer.mozilla.org/en-US/docs/Web/API/NavigatorLanguage/language) property. Must not exceed 8 characters. |
| **screen\_width** | integer | Yes | The screen width of the cardholder's browser. Value is obtained from the [`screen.width`](https://developer.mozilla.org/en-US/docs/Web/API/Screen/width) property. |
| **screen\_height** | integer | Yes | The screen height of the cardholder's browser. Value is obtained from the [`screen.height`](https://developer.mozilla.org/en-US/docs/Web/API/Screen/height) property. |
| **challenge\_window\_size** | string | Yes | Dimensions of the challenge window to be displayed to the cardholder. Supported values: `250x400`, `390x400`, `500x600`, `600x400`, `full-screen`. |
| **user\_agent** | string | Yes | The User-Agent provided by the cardholder's browser. |
| **color\_depth** | integer | Yes | The screen color depth of the cardholder's browser. Obtained using the [`screen.colorDepth`](https://developer.mozilla.org/en-US/docs/Web/API/Screen/colorDepth) property. Accepted values: `1`, `4`, `8`, `15`, `16`, `24`, `32`, `48`. |
| **time\_zone** | integer | Yes | The time difference between UTC time cardholder's browser time in minutes. Value is obtained from the [`getTimezoneOffset()`](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date/getTimezoneOffset) method. Note that the offet is positive if the local time zone is behind UTC and negative if it is ahead (For example, for UTC -5 timezone allowed values are `300` and `+300`, and for UTC +5 timezone allowed value is `-300`). |
| **ip\_address** | string | No | IP address of the cardholder's browser. |
| **javascript\_enabled** | boolean | No | Indicates whether JavaScript is enabled in the cardholder's browser. Default `true` |
| **java\_enabled** | boolean | No | Indicates whether Java is enabled in the cardholder's browser. Default `false` |

### (Optional) 3DS V2 Address Data

> Example address\_info objects, used both for billing and delivery address

```
"threeds2_data": {
  ...,
  "billing_address": {
    "address_line1": "8239 Louie Street",
    "city": "Coltenburgh",
    "country": "US",
    "postal_code": "84603",
    "state": "DC"
  },
  "delivery_address": {
    "address_line1": "Schallerallee 33",
    "city": "Ravensburg",
    "country": "DE",
    "postal_code": "82940"
  },
  ...
}
```

Address data is used in determining risk level for the transaction.
This information is used by the card issuer and might result in a higher amount of frictionless transactions.

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **address\_line1** | string | Yes | First line of the address. Maximum length is 50 characters. |
| **address\_line2** | string | No | Second line of the address. Maximum length is 50 characters. |
| **address\_line3** | string | No | Third line of the address. Maximum length is 50 characters. |
| **city** | string | Yes | City of the address. Maximum length is 50 characters. |
| **country** | string | Yes | Country of the address. Must be a [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **postal\_code** | string | Yes | Postal code of the address. Maximum length is 16 characters. |
| **state** | string | No | State of the address. Maximum length is 3 characters. Must be a country subdivision code defined in ISO 3166-2. |

### (Optional) 3DS V2 Cardholder Info

> Example cardholder\_info object

```
"threeds2_data": {
    ...,
    "cardholder_info": {
      "email_address": "[email protected]",
      "mobile_phone_number": "+353209120599",
      "home_phone_number": "+353209174412",
      "work_phone_number": "+353209134251"
    }
    ...
}
```

Additional info about the cardholder, that is used by card issuer to determine the risk level of the transaction.

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **email\_address** | string | Yes for Visa cards 1 | Email address of the cardholder. Max length 254 characters. |
| **mobile\_phone\_number** | string | Yes for Visa cards 1 | Mobile phone number provided by the cardholder. Max length 20 characters. |
| **work\_phone\_number** | string | Yes for Visa cards 1 | Work phone number provided by the cardholder. Max length 20 characters. |
| **home\_phone\_number** | string | Yes for Visa cards 1 | Home phone number provided by the cardholder. Max length 20 characters. |

1 At least one parameter - email or a phone number (mobile, work or home) - is required for Visa transactions

### Response

Returns a [payment object](#payment-object) if:

* Payment was successful - response code: `201`
* Payment is in a pending state - response code: `202`
* Payment was declined - response code: `402`

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

If a payment is in a pending state (status: `pending`) additional `threeds2_data` (3D Secure V2 flow) attribute is provided. Merchant must use provided information to redirect customer for an additional payment authorization steps. See: [3D Secure Program](#3d-secure-program) and [Finalize Pending Payment](#finalize-pending-payment)

If a payment was declined (status: `declined`) payment object contains `error` attribute explaining why this happened. A common reason for payment being declined is an invalid or expired card, or a valid card with insufficient available balance.

## 3D Secure Program

### 3D Secure Flow

If card is not enrolled in a 3D Secure program no additional authorization will be needed. You'll instantly receive a payment result.

### 3D Secure Integration Steps

> Example: 3D Secure v2 Redirection Page

```
<html>
   <head>
      <title>3-D Secure Example</title>
      <script type="text/javascript">
          function OnLoadEvent()
          {
            // Make the form post as soon as it has been loaded.
            document.ThreeDForm.submit();
          }
      </script>
   </head>
   <body onload="OnLoadEvent();">
      <p>
          If your browser does not start loading the page,
          press the button below.
          You will be sent back to this site after you
          authorize the transaction.
      </p>
      <form name="ThreeDForm" method="POST" action="{acs_url}">
          <button type=submit>Click Here</button>
          <input type="hidden" name="creq" value="{creq}" />
          <input type="hidden" name="threeDSSessionData" value="{your_identifier}" />
      </form>
   </body>
</html>
```

### 3D-Secure V2

1. Create a new [payment](#create-new-payment) providing `threeds2_data` parameter.
2. Check the returned payment object status
   * If the status is `approved` or `declined`, the payment process is complete and no further steps are required.
   * If the status is `pending` (HTTP Response code `202`), 3D-Secure authorization is required.
3. The returned payment object will have `threeds2_data` object assigned, which will have `acs_url` and `creq` attributes assigned.
4. The next step is to initiate the redirect to customer's issuing bank ACS (Access Control Server) to perform 3D-Secure authorization. This should be done by making a POST request to the ACS. The example can be seen on the right.
   * Set form action parameter to the `acs_url` value received in payment response
   * Set `creq` parameter to the `creq` value received in payment response.
   * The `threeDSSessionData` parameter could be set to freely chosen value. It is advisable to set a unique identifier (for example, order ID) of the payment in your system. This way the incoming callback could be mapped to the exact payment request. Note that this parameter should be Base64URL-encoded without padding, as specified in [RFC 7515](https://tools.ietf.org/html/rfc7515#page-5).
5. Once redirected, the cardholder will perform necessary steps to authenticate. The exact steps are determined by the issuing bank.
6. If the cardholder performs the authentication successfully, you will receive a callback to the `notification_url` provided in the initial payment request. The callback consists of the following parameters:
   * `cres` - challenge response. This value should be sent to Cardinity during the [payment finalization](#finalize-pending-payment).
   * `threeDSSessionData` - unique identifier echoed back. This value is not processed by the ACS and is returned unchanged.
7. Send a PATCH request to Cardinity as described in [Finalize Pending Payment](#finalize-pending-payment) providing `cres` parameter data received from ACS as `cres` attribute.
8. Cardinity will finalize the payment and return back it's result.

3D Secure form should not contain any additional input fields, as they are not expected by the ACS servers and might result in errors.
Additionaly, the `<form>` element should not have an `enctype` attribute, as it is not expected by the ACS servers and has been reported to result in errors.

### 3D-Secure V1

3D-Secure V1 is no longer supported by VISA and Mastercard.

## Finalize pending payment

> 3D Secure V2 Example Request

```
<?php
use Cardinity\Client;
use Cardinity\Method\Payment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Payment\Finalize($payment->getId(), 'PARES_RECEIVED_FROM_ACS');
/** @type Cardinity\Method\Payment\Payment */
$payment = $client->call($method);

/** @type Cardinity\Method\Payment\Payment */
$method = new Payment\Finalize(
    $payment->getId(), // payment object received from API call
    $auth->getCreq(), // payment object received from API call
    true // BOOL `true` to enable 3D secure V2 parameters
);
// again use same try ... catch block
try {
    $payment = $client->call($method);
}
// same catch blocks as in Payment\Create...
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

/**
 * paymentId - ID of a pending payment
 * cRes - data received from ACS
 */
Result<Payment> result = client.finalizePaymentV2(paymentId, cRes);

if (result.isValid()) {
    /** Request was valid and payment was approved. */
    if (result.getItem().getStatus() == Payment.Status.APPROVED) {
        UUID paymentId = result.getItem().getId();
        // proceed with successful payment flow
    }
}

/** Request was valid but payment was declined. */
else if (result.isValid()) {
    String declineReason = result.getItem().getError();
    // proceed with declined payment flow
}

/** Request was invalid. */
else {
    CardinityError error = result.getCardinityError();
    // log error details for debugging
    // proceed with error handling flow
}
```

```
curl --request PATCH https://api.cardinity.com/v1/payments/cb5e1c95-7685-4499-a2b1-ae0f28297b92 \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{
    "cres": "kjhdH9sd89dsoi.......",
}'
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const Finalize = Cardinity.finalize()

// callback listening function
app.post('/', function (req, res) {
    if (req.body.PaRes) {
        // finalize 3dsv1 if `PaRes` parameter is received
        var finalize_obj = new Finalize({
        'id': req.body.MD,
        'authorize_data': req.body.PaRes
    })
    } else if (req.body.cres) {
        // finalize 3dsv1 if `cres` parameter is received
        var finalize_obj = new Finalize({
            'id': req.body.threeDSSessionData,
            'cres': req.body.cres,
            'threedsv2': true
        });
    }
    if (finalize_obj.errors) {
        // show errors if exist
        res.end(JSON.stringify(finalize_obj.errors, null, 2));
    } else {
        client.call(finalize_obj).then(function (response) {
            if (response.status == 'approved')  {
                // handle successfully finished payment.
            }
        }).catch(function (error) {
            // show errors if exist
            res.end(JSON.stringify(error, null, 2));
        });
    }
});
```

To finalize a pending payment you have to send a PATCH request for that payment providing authorization information.

### 3D Secure V2

Send only `cres` parameter and its value as received from 3D Secure ACS.

### HTTP Request

`PATCH https://api.cardinity.com/v1/payments/{PAYMENT_ID}`

### Response

Returns a [payment object](#payment-object) if:

* Payment was successful - response code: `201`
* Payment was declined - response code: `402`

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

If a payment was declined (status: `declined`) payment object contains error attribute explaining why this happened. A common reason for payment being declined is an invalid or expired card, or a valid card with insufficient available balance.

## Create recurring payment

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\Payment;
use Cardinity\Exception;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Payment\Create([
    'amount' => 50.00,
    'currency' => 'EUR',
    'settle' => false,
    'description' => 'some description',
    'order_id' => '12345678',
    'country' => 'LT',
    'payment_method' => Payment\Create::RECURRING,
    'payment_instrument' => [
        'payment_id' => $paymentId
    ],
]);

/**
* In case payment could not be processed exception will be thrown.
* In this example only Declined exception is handled. However there is more of them.
* See Error Codes section for detailed list.
*/
try {
    /** @type Cardinity\Method\Payment\Payment */
    $payment = $client->call($method);
} catch (Exception\Declined $exception) {
    /** @type Cardinity\Method\Payment\Payment */
    $payment = $exception->getResult();
    $status = $payment->getStatus(); // value will be 'declined'
    $errors = $exception->getErrors(); // list of errors occurred
}

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Payment payment = new Payment();
payment.setAmount(new BigDecimal(10));
payment.setCurrency("EUR");
payment.setCountry("LT");
payment.setPaymentMethod(Payment.Method.RECURRING);
Recurring recurringPayment = new Recurring();
// set to ID of a previous payment
recurringPayment.setPaymentId(previousPaymentId);
payment.setPaymentInstrument(recurringPayment);

Result<Payment> result = client.createPayment(payment);

/** Request was valid and payment was approved. */
if (result.isValid() && result.getItem().getStatus() == Payment.Status.APPROVED) {
    UUID paymentId = result.getItem().getId();
    // proceed with successful payment flow
}

/** Request was valid but payment was declined. */
else if (result.isValid()) {
    String declineReason = result.getItem().getError();
    // proceed with declined payment flow
}

/** Request was invalid. */
else {
    CardinityError error = result.getCardinityError();
    // log error details for debugging
    // proceed with error handling flow
}
```

```
curl https://api.cardinity.com/v1/payments \
-H "Content-Type: application/json" \
-H "Authorization: OAuth <OAuth Details>" \
-d '{
    "amount": "50.00",
    "currency": "EUR",
    "settle": false,
    "description": "some description",
    "order_id": "12345678",
    "country": "LT",
    "payment_method": "recurring",
    "payment_instrument": {
        "payment_id": "ba3119f2-9a73-11e4-89d3-123b93f75cba"
    }
}'

# Response JSON
{
    "id": "ba31174a-9a73-11e4-89d3-123b93f75cba",
    "amount": "50.00",
    "currency": "EUR",
    "created": "2014-12-19T11:52:53Z",
    "type": "authorization",
    "live": false,
    "status": "approved",
    "order_id": "12345678",
    "description": "some description",
    "country": "LT",
    "payment_method": "card",
    "payment_instrument": {
        "card_brand": "Visa",
        "pan": "1111",
        "exp_year": 2021,
        "exp_month": 11,
        "holder": "Mike Dough"
    }
}
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const Recurring = Cardinity.recurring()

const recurring = new Recurring({
    "amount": "50.00",
    "currency": "EUR",
    "settle": false,
    "description": "some description",
    "order_id": "12345678",
    "country": "LT",
    "payment_instrument": {
        "payment_id": "INITAL_PAYMENT_ID",
    },
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(recurring).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To process a recurring payment you have to create a new payment object with `payment_method` attribute set to `recurring` and provide ID of the previous successful payment in a `payment_instrument` object. Same card will be used to create a new payment.

### HTTP Request

`POST https://api.cardinity.com/v1/payments`

### Request Attributes

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **amount** | decimal | Yes | Amount to charge. Only positive values are allowed. Format: `#0.00`, two decimal places precision is required. |
| **currency** | string | Yes | Three-letter ISO currency code representing the currency of the amount. |
| **settle** | boolean | No | Default: `true`. Indicates payment type: `true` - purchase, `false` - authorization. Purchase encapsulates authorization and settlement steps in one action. |
| **order\_id** | string | No | Order ID provided by a merchant. Must be between 2 and 50 characters [A-Za-z0-9'.-]. |
| **description** | string | No | Payment description provided by a merchant. Maximum length 255 characters. |
| **country** | string | Yes | Country of a customer obtained via geolocation services or entered manually. [ISO 3166-1](https://www.iso.org/obp/ui/#search) alpha-2 country code. |
| **payment\_method** | string | Yes | Can only be: `recurring`. |
| **payment\_instrument** | object | Yes | Payment instrument representing earlier described payment\_method. See object description below. |

### Payment Instrument - recurring

| Name | Type | Required | Description |
| --- | --- | --- | --- |
| **payment\_id** | string | Yes | ID of the successful payment in the past. |

### Response

Returns a [payment object](#payment-object) if:

* Payment was successful - response code: `201`
* Payment was declined - response code: `402`

Returned payment object contains `payment_instrument` which was used in the initial payment.

Returns an [error object](#error-object-attributes) otherwise. Response codes: `400`, `401`, `405`, `500`, `503`.

If a payment was declined (status: `declined`) payment object contains error attribute explaining why this happened. A common reason for payment being declined is an invalid or expired card, or a valid card with insufficient available balance.

Recurring payments never require additional authorization steps thus payment can not be in a pending state.

## Get existing payment

> Request Example

```
<?php

use Cardinity\Client;
use Cardinity\Method\Payment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Payment\Get($payment->getId());
/** @type Cardinity\Method\Payment\Payment */
$payment = $client->call($method);

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<Payment> result = client.getPayment(paymentId);
if (result.isValid()) {
    Payment payment = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments/cb5e1c95-7685-4499-a2b1-ae0f28297b92 \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const GetPayment = Cardinity.getPayment()

const payments = new GetPayment({
    "id": "PAYMENT_UUID",
})

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(payments).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve a specific payment you have to send GET request providing an ID of a payment.

### HTTP Request

`GET https://api.cardinity.com/v1/payments/{PAYMENT_ID}`

### Response

Returns a [payment object](#payment-object) if payment was found. Response code: `200`.

Returns an [error object](#error-object-attributes) if payment was not found. Response code: `404`.

## Get all payments

> Example Request

```
<?php

use Cardinity\Client;
use Cardinity\Method\Payment;

$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

$method = new Payment\GetAll();
$result = $client->call($method);
/** @type Cardinity\Method\Payment\Payment */
$payment = $result[0];

?>
```

```
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);

Result<List<Payment>> result = client.getPayments();
if (result.isValid()) {
    List<Payment> payments = result.getItem();
}
else {
    CardinityError error = result.getCardinityError();
}
```

```
curl https://api.cardinity.com/v1/payments \
  -H "Content-Type: application/json" \
  -H "Authorization: OAuth <OAuth Details>"

# Response JSON
[
   {
      "id": "cb5e1c95-7685-4499-a2b1-ae0f28297b92",
      "amount": "20.00",
      "currency": "EUR",
      "created": "2014-12-17T09:46:11Z",
      "type": "authorization",
      "live": false,
      "description": "some description",
      "status": "declined",
      "error": "33333: 3D Secure Authorization Failed.",
      "country": "LT",
      "payment_method": "card",
      "payment_instrument":{
         "card_brand": "Visa",
         "pan": "0006",
         "exp_year": 2017,
         "exp_month": 5,
         "holder": "John Smith"
      }
   },
   {
      "id": "1379c6bb-dcd9-4669-8846-85a278c2aa7f",
      "amount": "20.00",
      "currency": "EUR",
      "created": "2014-12-17T09:44:01Z",
      "type": "authorization",
      "live": false,
      "description": "some description",
      "status": "approved",
      "country": "LT",
      "payment_method": "card",
      "payment_instrument":{
         "card_brand": "Visa",
         "pan": "4447",
         "exp_year": 2017,
         "exp_month": 5,
         "holder": "John Smith"
      }
   }
]
```

```
const Cardinity = require('cardinity-nodejs')
const Client = Cardinity.client()
const GetPayment = Cardinity.getPayment()

const payments = new GetPayment(NUMBER_OF_PAYMENTS_TO_GET)

const client = new Client('YOUR_CONSUMER_KEY', 'YOUR_CONSUMER_SECRET')
client.call(payments).then(function(response){
    // Deal with response
}).catch(function (error){
    // Deal with error
});
```

To retrieve all payments you have to send a GET request. An optional `limit` parameter can be used to specify a number of last payments to be returned. *Default*: 10 last payments.

### HTTP Request

`GET https://api.cardinity.com/v1/payments`

### Query Parameters

| Parameter | Default | Description |
| --- | --- | --- |
| limit | 10 | Number of last payments to be returned. |

### Response

Returns a list of [payment objects](#payment-object). Response code: `200`.
