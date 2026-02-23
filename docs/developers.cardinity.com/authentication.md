---
title: Authentication
---

# Authentication

> Authentication Example

```
<?php

/** 
* You don't have to bother about authentication. 
* It is handled auto-magically behind the scenes.
* You just have to initialize the client object. 
*/
use Cardinity\Client;
$client = Client::create([
    'consumerKey' => 'YOUR_CONSUMER_KEY',
    'consumerSecret' => 'YOUR_CONSUMER_SECRET',
]);

?>
```

```
/** 
* You don't have to bother about authentication. 
* It is handled auto-magically behind the scenes.
* You just have to initialize the client object. 
*/
CardinityClient client = new CardinityClient(consumerKey, consumerSecret);
```

```