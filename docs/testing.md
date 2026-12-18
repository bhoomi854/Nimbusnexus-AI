# Verification

Run scripts/test.ps1 for backend tests and the production build. To enable the full isolated suite, authorize the development user for the dedicated nimbusnexus_test database, then run the following from the project root. Do not grant test access to a production web account.

```powershell
$env:RUN_ATLAS_TESTS='1'
.\scripts\test.ps1
Remove-Item Env:RUN_ATLAS_TESTS
```

The gated weather write test initializes nimbusnexus_test twice and verifies ten-city seeding, upsert, uniqueness, retrieval and null rainfall. The isolated account test checks signup, normalization, duplicate rejection, Argon2id, password validation, login, protected data, sign-out, revocation and expiration. Test records stay in the isolated database. Weather unit tests isolate authorization so offline responses can be exercised independently.

With both servers running and Chrome installed, run scripts/test.ps1 -Browser. This installs Playwright under .local, checks login, signup, profile, password visibility, persistence, logout, all eight routes, responsive sizing, filters and CSV downloads. Browser and CLI integration checks register randomly named temporary accounts against the configured application and remove only those fixtures afterwards. They read weather data. Run the browser suite on a development instance.

From backend, run the virtual environment Python with -m scripts.verify_minor to check the seven-day period. Use -m scripts.verify_archive for full coverage. Both use the real authentication API. Neither imports weather records. See IMPLEMENTATION_STATUS.md for observed counts.