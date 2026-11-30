# Pro mode

Coach mode is currently available to everyone. It tracks made and missed shots for the whole team and records timings by player. See the [device specification](SPEC.md#8a-competition-and-coach-screens) for the two Coach pages, the [startup controls](SPEC.md#start-up-modes) for how to enter, and the [databank format](DATABANK.md) for exported Coach games.

## Planned paid unlock

The proposed companion app would unlock Pro features over Bluetooth. It would send a licence tied to the device's unique ID and signed with the publisher's private key. The firmware would verify it using an embedded public key and store it in flash. The device could verify the saved licence offline. Bluetooth licensing is a future feature.

## Original design

![Early Coach layout concept](mockups/pro/coach-mode.png)

The [current mode mockups](mockups/modes.png) show the layouts the firmware uses.
