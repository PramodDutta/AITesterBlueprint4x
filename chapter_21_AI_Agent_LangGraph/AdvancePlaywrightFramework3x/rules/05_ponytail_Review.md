# Ponytail review

Read the finished change once more and ask which lines can be removed while preserving the feature, the failure signal and the reader's ability to understand it.

- **Reuse setup with a stated guarantee.** If a checkout test starts with `validLogin`, remove the repeated login steps. Keep the destination check that establishes the shopper reached inventory. When login itself is under test, keep the action visible. [Checkout review example](../src/tests/e2e/e2e-checkout_validFixture_PonyTail_Review.spec.ts)
- **Use one expected value.** Build a booking payload once, send it, and compare the response to that payload. Keep the separate GET after an update because it proves persistence. Keep the GET after deletion because it proves the resource is gone. [Booking review example](../src/tests/apiTests/03_restfulbooker_fixture_e2e/booking-crud.e2e_PonyTail_Review.spec.ts)
- **Remove duplicate reporting.** If a log, attachment and trace all record the same action, keep the evidence the reviewer uses. Preserve named business steps, distinct failures and screenshots that show the outcome.
- **Keep the change readable.** Prefer a native matcher or an existing method when it states the intent directly. Remove unused files, forwarding wrappers and abstractions introduced by the change. Avoid dense expressions or combined test cases just to reduce line count.

**Review decision.** For each proposed cut, identify what provides the same behavior or evidence afterward. Report the file, line, replacement and estimated lines saved when useful. Keep the original code if the cut would weaken functionality, security, readability or test coverage.
