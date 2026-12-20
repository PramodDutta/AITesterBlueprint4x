import { expect, test } from '@fixtures/test-base';
/* eslint-disable */
// ESLint demo: npm run lint -- src/tests/e2e/e2e-checkout-eslint-error.spec.ts
test.only('a shopper proceeds from the cart to checkout', async ({ page, loginWithSelectedItem }) => {
    await loginWithSelectedItem.inventoryPage.openCart();

    await page.waitForTimeout(1000);

    await page.locator('[data-test="checkout"]').click({ force: true });
    await expect(page).toHaveURL(/checkout-step-one\.html$/);
});
/* eslint-enable */