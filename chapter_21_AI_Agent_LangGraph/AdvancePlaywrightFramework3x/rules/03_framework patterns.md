# Framework patterns

A reviewer should be able to follow a scenario from its spec to its setup, action and assertion using the same names and folders as neighboring tests.

| When changing | Follow this pattern |
| --- | --- |
| TTACart checkout or login | Put the journey in `src/tests/e2e/*.spec.ts` and request the page or state from `@fixtures/test-base`. For a cart that already contains a product, use `loginWithSelectedItem`. For a test of login itself, start before authentication. [UI fixtures](../src/fixtures/test-base.ts) |
| A page action | Keep the stable locator and interaction in the corresponding class in `src/pages/`. Follow its `BasePage`, `private readonly` locator and `this.el` conventions. Await actions and assert the resulting state with a Playwright matcher. [Checkout page object](../src/pages/CheckoutCompletePage.ts) |
| A Restful Booker workflow | Use `@fixtures/booker.fixture` for `bookingApi`. Keep endpoint and managed-token behavior in `BookingApi`, reusable HTTP operations in `ApiHelper`, and payload builders in `src/testdata/`. A raw HTTP lesson can use Playwright's built-in `request` fixture. [Booking fixture](../src/fixtures/booker.fixture.ts) · [Booking service](../src/api/BookingApi.ts) |
| Environment or data | Resolve the target URL through the existing configuration. Raw Booker specs with relative paths need a Booker base URL. Use `DataGenerator` or the booking builder for synthetic data and pin the values the scenario depends on. [Runner configuration](../playwright.config.ts) · [Booking data](../src/testdata/booking.data.ts) |
| Steps and screenshots | Follow the [checkout visual-step spec](../src/tests/e2e/e2e-checkout-with-visualStep.spec.ts) for TTACart E2E journeys. Wrap each page-level action and its outcome in an awaited `visualStep`. With `ATTACH_SCREENSHOTS=true`, the helper captures the page when the callback finishes. End each step on the page named in its title and mask any visible credential hints. [Visual steps](../src/utils/visualSteps.ts) |

Keep UI, API and AI specs under `src/tests/e2e/`, `src/tests/apiTests/` and `src/tests/aiTests/` respectively. Follow the existing `*.spec.ts` convention and use the path aliases defined in [tsconfig.json](../tsconfig.json). These folders currently share the `chromium` project. Confirm discovery with `npx playwright test --list --project=chromium`.

**Review decision.** Request a change if a spec reimplements an existing fixture, page action or utility. If the existing design cannot express the requirement clearly, identify the missing behavior and explain the proposed pattern.
