# GAMGUI for Android

This is the start of a Kotlin-native Android implementation. It calls the
Google Workspace Admin SDK directly; it does not run GAM7 or the desktop
Tkinter application. The first slice is deliberately read-only: browse
Workspace users and organizational units, filter loaded results, and page
through the directory.

## Google Cloud setup

1. Use a Google Cloud project with the Admin SDK API enabled.
2. Configure an Android OAuth client for package `com.gamgui.android`, using
   the signing certificate fingerprint for the build you install.
3. Ensure the Workspace administrator account is allowed to grant the
   `admin.directory.user.readonly` and `admin.directory.orgunit.readonly`
   scopes.
4. Open this `android` directory in Android Studio and run the `app`
   configuration on a Google Play services-enabled Android device.

For an app used only inside one Workspace organization, configure the OAuth
consent screen for internal use when available. External distribution may
require Google's OAuth verification for the requested Admin SDK scopes.

The app requests only those two read-only scopes. Access tokens stay in
memory and are not written to app storage. A 401 response requires the
administrator to authorize again; API permission errors are shown in the UI.

## Current scope

This is a foundation, not full GAMGUI parity. It does not create, edit, or
delete accounts or OUs, and it does not yet include GAMGUI's other task
categories and workflows. Those require separate API-backed implementations
and appropriately reviewed OAuth scopes.
