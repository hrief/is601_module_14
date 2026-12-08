# Module 14 reflection

The project started with a calculation dashboard and API routes for basic arithmetic. Editing exposed an important database detail. The operation determines which SQLAlchemy subclass loads a calculation. Assigning a new operation to an existing ORM object would leave it using the old subclass. The update now computes the result with the requested operation and writes the operation, operands, and result together under a row lock. The browser test reloads the detail page to verify that the saved calculation uses the new operation.

The original forms accepted partial numbers and discarded operands they could not parse. A typo could therefore produce a different calculation. Sharing one parser between Add and Edit lets both reject the whole submission when an operand is malformed. The API independently validates direct requests.

The browser tests exercise the dashboard from sign-in through deletion. The ownership test registers a second account, and the stale-edit test deletes a calculation while its form is still open. These caught failure modes that a successful arithmetic test alone would miss. The tests also check that a rejected edit leaves the saved calculation intact.

The first GitHub Actions run stopped before the tests because Playwright 1.50 could not install Chromium on the default Ubuntu 26.04 runner. Pinning the test job to Ubuntu 24.04 kept the test environment compatible with the browser version. The image scan also caught outdated runtime dependencies, so I updated the affected packages and reran the browser and API tests. The workflow uploads the application screenshots and uses the image scan to gate publishing to Docker Hub.

The final scan passed after I removed pip from the runtime image. Pip was needed to install dependencies during the build, and it bundled an older setuptools copy separately from the installed version. The rebuilt container passed its health check. GitHub Actions then published the AMD64 and ARM64 image under both `latest` and the tested commit SHA. [Successful run](https://github.com/hrief/is601_module_14/actions/runs/48133880417) · [Registry screenshot](screenshots/07-docker-hub.png)
