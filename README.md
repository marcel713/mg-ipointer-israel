# MG iPointer Israel (Home Assistant)

Custom Home Assistant integration for reading vehicle information from the Israeli Pointer iPointer service. Initial target: MG ZS EV (2021).

## Features

- SMS-based iPointer authentication (mobile number + vehicle registration).
- Battery state of charge.
- Estimated driving range (if returned by the account/API).
- Charging status and estimated charge completion (if returned).
- GPS vehicle location (if returned).
- Configurable polling interval (defaults to 5 minutes via integration options).

This is a community integration and is not affiliated with MG, Pointer, or Carasso. It does not send remote vehicle commands.

## Installation with HACS

1. In HACS, open **Integrations**.
2. Select the three-dot menu and **Custom repositories**.
3. Add `https://github.com/marcel713/mg-ipointer-israel` as category **Integration**.
4. Find **MG iPointer Israel** and download it.
5. Restart Home Assistant.
6. Go to **Settings → Devices & services → Add integration** and search for **MG iPointer Israel**.
7. Enter the mobile number used by the iPointer app and the vehicle registration number, then enter the SMS code.

## Important

The iPointer API is not publicly documented. Vehicle fields can vary by vehicle/account. This first version is an experimental integration; some sensors may remain unavailable until the actual response from the MG vehicle is verified. Please report issues without posting phone numbers, registration numbers, SMS codes, or access tokens.

## Privacy

Credentials and tokens are stored in the Home Assistant config entry. Logs are designed not to print credentials or API response payloads.
