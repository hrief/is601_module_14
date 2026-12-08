# Module 14 reflection

The project started with a calculation dashboard and API routes for basic arithmetic. Editing exposed an important database detail. The operation determines which SQLAlchemy subclass loads a calculation. Assigning a new operation to an existing ORM object would leave it using the old subclass. The update now computes the result with the requested operation and writes the operation, operands, and result together under a row lock. The browser test reloads the detail page to verify that the saved calculation uses the new operation.

The original forms accepted partial numbers and discarded operands they could not parse. A typo could therefore produce a different calculation. Sharing one parser between Add and Edit lets both reject the whole submission when an operand is malformed. The API independently validates direct requests.

The browser tests exercise the dashboard from sign-in through deletion. The ownership test registers a second account, and the stale-edit test deletes a calculation while its form is still open. These caught failure modes that a successful arithmetic test alone would miss. The tests also check that a rejected edit leaves the saved calculation intact.

The CI workflow installs Chromium and uploads screenshots from the browser tests. The image build and vulnerability scan gate the Docker Hub publish step. Publishing depends on access to the target registry. A successful Actions run and its matching Docker Hub commit tag are the evidence for deployment.
