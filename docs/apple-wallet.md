# Student Verse in Apple Wallet

The iOS Profile screen presents Apple's Add to Apple Wallet sheet. The pass uses Apple's generic layout and the colors and artwork from the Student Verse identity card. The authenticated endpoint uses the profile approved by the existing account verification flow.

Set these server-side variables before releasing the iOS build:

| Variable | Value |
| --- | --- |
| `APPLE_WALLET_PASS_TYPE_ID` | Registered Pass Type ID, such as `pass.com.studentverse.app.identity` |
| `APPLE_WALLET_TEAM_ID` | Apple Developer team that owns the Pass Type ID |
| `APPLE_WALLET_SIGNING_P12_BASE64` | Base64-encoded PKCS#12 export with the Pass Type ID certificate and private key |
| `APPLE_WALLET_SIGNING_P12_PASSWORD` | Password used when exporting the PKCS#12 file |
| `APPLE_WALLET_WWDR_CERT_BASE64` | Base64-encoded DER Apple WWDR intermediate that issued the Pass Type ID certificate |

Deploy the signing endpoint, then use a new iOS build with the native Wallet module. On an iPhone signed into Apple Wallet, sign in to Student Verse with an approved account, open Profile, and add the pass. Confirm that Wallet shows the correct name, university, ID, and expiration.

The pass reflects the profile at issuance. To refresh it, add it again from Profile. The same serial number identifies the replacement.
