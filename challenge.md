* Get a NFC RFID (13.57 MHz) tag with a fixed UID
    * You can buy one from the Telnet guys for a couple of EUR
    * You can use any NFC tag you have on you (including contactless credit/debit cards, office access cards, etc)
    * You can create one on your Flipper Zero
    * You can NOT use your phone/smartwatch, since its UID changes on each read (to maintain privacy)
* Touch the RFID tag to the Hotwire reader (7-segment display will display "rFid")
* Complete the Hotwire with no errors
* Touch the RFID tag to the Hotwire reader agin
* Hotwire printer will print a receipt containing:
    * Server address
    * Username
    * Time it took you to complete the Hotwire
* Connect to the server using telnet
    * Enter the username from the receipt when prompted
    * Use an empty (or random) password
* You'll get the following message:

```
ERROR: Wrong password

Pass: ucase(LEFT(SHA256(RFID | BRAILLECONST), 8))
      where RFID = (Byte 00-03) UID from RFID TAG e.g: 01AF0203, 
      for BRAILLECONST check in the vicinity of the cat
Hint: | means concatenation
```

* To get the `RFID`, read your tag's UID
    * Using TagInfo or a similar app on your Android phone
    * Using your Flipper Zero
* To get the `BRAILLECONST`, find the 3D-printed plaque bolted to the table left of the cat's case. It has a braille
  message with the following content:

```
time of your first hotwire game in ms plus catsecret
```

* Notice that the cat's eyes blink in a certain pattern - the left eye blinks at a constant frequency, with a 1/2 duty
  cycle. The left eye blinks occasionally. There is an I2C logo at the bottom right of the cat's box.
* To get the `catsecret`, you need to read the message that's being transmitted by the LEDs in the cat's eyes.
    * The left LED represents an I2C SCL signal, and the right eye represents an I2C SDA signal.
* To decode the message, you need to capture the entire message by taking a video of the cat's eyes:
    * The duration of the message sequence is 6-ish minutes.
    * Right LED changes color when the sequence repeats (i.e. green for 6 minutes, then blue for 6 minutes, etc.).
    * If you want to take the shortest video possible, you need to wait for the right LED to change color - otherwise,
      you might end need up to 12 minutes of video.
* You need to write code to extract the I2C signals from the video - using OpenCV or something similar
* You need to write code to decode the extracted I2C signals using the protocol specification to get the I2C bitstream.
    * Detect I2C START condition
    * Read each bit on SCL rising edge
    * Detect I2C STOP condition
* You need to write code to parse the I2C bitstream into frames
    * Frame address
    * Frame bytes
* The message contains a single frame, with a 7-bit address (the address doesn't matter). The bytes of the frame are
  ASCII characters with the following message:

```
Play Hotwire with RFID-TAG, catsecret=23
```

```shell
python 1_i2c.py
```

* Write code to calculate the password according to the password hint:
    * Get the first 4 bytes of the UID of the NFC tag as hex ASCII characters (`[0-9A-F]{8}`)
    * Get your first hotwire time in seconds, multiply it by 1000 to get it in milliseconds, and add 23 (the catsecret).
      Get the resulting 6 digit number and represent it as 6 ASCII characters (`[0-9]{6}`)
    * Concatenate the aforementioned two strings, hash them using SHA256, get the hash as hex ASCII characters, get the
      first 8 characters in uppercase
      (`Pass: UCASE(LEFT(SHA256(RFID | INT(HOTWIRE_TIME * 1000 + 23)), 8))`)
* Login to the telnet server using the username and calculated password
* Get the base64-encoded binary blob from the telnet server response, decode it from base64 to its original bytes and
  save it as a file

```shell
python 2_telnet.py -u <telnet_username> -r <rfid_uid> -f <hotwire_time> -c 23 -n <nick> -o keepass.kdbx
```

* The file is a KeePass vault - we need the password.
* There are TELNET - Klartext Reden posters around the entire conference venue, that have a section containing a message
  written in braille.
* Find as many posters as you can and take photos of them.
* Run the photos through a braille reader - e.g. https://angelina-reader.com/
* The reader doesn't read the braille perfectly, there usually are lighting/aspect issues with the photos. Fix the
  errors manually.
* The braille messages contain rules describing the charset of KeePass vault password. There is one rule for each letter
  of your telnet username. If you have one rule that matches each letter of your username, you have enough posters - you
  don't need to look for more.
* Write code to compute the password charset, and to generate a wordlist with all possible combinations of the password
  charset
* Use `keepass2john` ot extract the hash of the password from the KeePass vault in a john-compatible format
* Use `john` to crack the password using the wordlist

```shell
python 3_posters.py -u <telnet_username> -o keepass.wordlist
keepass2john keepass.kdbx > keepass.hash
john --wordlist=keepass.wordlist --pot=keepass.pot keepass.hash
```

* Open the KeePass vault using the password from keepass.pot
* The vault contains a number of entries, but only the one with the name `TELNET` is significant. It contains:
    * in the Notes field: a CSV list of events that occurred at certain airports, with the following columns:
      `TIME;SITE;EVENT`. There are 8 events in the list.
    * as an attachment: a SSH private key. The key is encrypted with a passphrase.
* Get the list of airport events from the Notes field of the TELNET entry, save it to a file (airports.txt)
* Look at the wire box next to the cat.
    * Notice that the number of events (8) is the same as the number of the wires in the wire box next to the cat.
    * Notice that each event description begins with a letter in the A-H range, without repetition.
    * This seems like it might be a clue on how to plug the wires, mapping a number (the index of the entry) to a
      letter (the first letter of the event description)
    * The entries are already sorted by time, so you try to plug the wires according to that ordering. Doesn't work.
    * Notice that it says "UTC only" on the printer next to the wires. You need to convert the times of each entry from
      the local timezone of the airport, to UTC, and order them that way.
    * Find a lookup table for airport timezones on the Internet
    * Write code that looks up each airport, parses the time of the event, localizes it according to the local timezone,
      and then converts it in UTC, orders the events by the UTC time, and displays the output
    * When you plug in the wires according to that mapping, touch the NFC tag to the reader next to the box, and you get
      a receipt from the printer with the passphrase for the SSH private key.

```shell
python 4_airports.py peter/airports.txt
```

* Get the SSH private key from the attachments of the TELNET entry, save it to a file (private-key)
* Try to login to the SSH server described in the TELNET entry, with the address, username and private-key from the
  KeePass vault.
    * The authentication process succeeds, i.e. your private key is accepted by the server
    * No shell is spawned, and the SSH client exits immediately.
    * This is an indication of the following:
        * The SSH server is configured with `PermitTTY no`
        * The user does not have a valid shell in `/etc/passwd`
    * This means we cannot use the SSH session to execute commands on the server.
    * However, we could use it to for port tunneling.
    * Since we're doing the TELNET challenge, we'll try to forward port `23` on the `lo` interface of the server to a
      local port - let's say `2323`: `-L2323:localhost:23`
    * In order to instruct the ssh client to avoid requesting a pty/shell from the server, we'll use the -N option: `-N`
* Once the tunnel is established, we can use telnet to log into the telnet server via the SSH port tunnel:
  `telnet localhost 2323`
    * We get a greeting banner, and a question: `Enter title for ISBN 1234567890123?`
    * Once we figure out what the book title for that ISBN is, and enter it into the prompt, the server responds with -
      yes, that is correct, but it was too slow - you need to do it within 3 seconds.
    * That is purposefully impossible to do by hand
    * We need to write code that calls an ISBN lookup API, and returns a book title for a given ISBN
    * We need to write code that logs into the telnet sever, parses the question prompt to get the ISBN, calls the API,
      and enters the book title.
    * Once the code answers the question, we get the following output from the server:
      `To make the cat wave present it with the following token: 0x123456ABC`

```shell
ssh -i private-key <telnet_username>@telnet.tt23.it -N -L2323:localhost:23
python 5_books.py -P 2323 -u <telnet_username> -p <telnet_password> 
```

* Create a QR code, containing the token as ASCII characters, including the 0x prefix.
    * You can do that with an app on your Android or iOS phone
    * Using a website with your phone or computer
    * Using a QR code generation library
* Once you have a QR code, you need to show it to the camera inside the cat's box, by turning your device's screen
  towards the cat, so that the camera can get the code in view

### The cat waves, and you get a free tshirt!