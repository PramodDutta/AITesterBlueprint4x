# Avoid overengineering

Start with the smallest design that meets the current requirement. Keep the steps readable (KISS), reuse behavior with the same meaning (DRY), and defer features until there is a caller that needs them (YAGNI).

- Search the existing page objects, fixtures, utilities and their callers before adding another function, interface or class. For example, `rg -n 'buildBookingFromGenerator' src` shows where booking payloads already come from. Use its overrides when a scenario needs one specific field. [Booking builder](../src/testdata/booking.data.ts)
- Keep a short, one-use expression close to the test. Extract repeated business behavior when one implementation will keep callers consistent. Similar-looking tests can still exercise different contracts.
- Give a new abstraction a concrete responsibility. `BookingApi` owns token renewal because several authenticated operations share that behavior. A new base service, factory or interface just to forward a booking call adds another file to follow. Check actual callers, including fixture injection and reporter registration, before deleting an apparent orphan. [Booking service](../src/api/BookingApi.ts)
- Prefer native Playwright matchers and TypeScript types. Use the existing AJV schema or JSONPath utilities when the API contract calls for them. For a new dependency, identify the required capability and why the installed tools cannot provide it. [Schema example](../src/tests/apiTests/05_ajv_jsonschema_validator/booking-crud.e2e.spec.ts)

**Review decision.** For a proposed abstraction, name its current callers and the behavior it owns. Request simplification when a direct implementation covers the same cases and is easier to read. Preserve boundaries that protect credentials, isolate state or explain failures.
