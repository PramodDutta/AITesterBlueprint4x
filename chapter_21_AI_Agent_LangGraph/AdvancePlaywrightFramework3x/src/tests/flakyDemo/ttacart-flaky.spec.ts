/**
 * DELIBERATELY FLAKY tests for the Chapter 21 flaky test analyzer.
 *
 * Each one passes about half the time, for a reason you will meet in real suites.
 * Nothing here knows which build is running, so every run gives different results.
 * Do not copy these patterns into real tests.
 *
 *   npx playwright test src/tests/flakyDemo
 */

import { test, expect } from '@fixtures/test-base';
import { credentials } from '@config/credentials';

test.describe('@Flaky TTACart flaky demo', () => {
    // FLAKY APP: TTACart ignores about 30% of error_user's "Add to cart" clicks.
    // The test is correct. Two clicks both register about 49% of the time.
    test('error_user adds two products to the cart', async ({ page, loginPage, inventoryPage }) => {
        await loginPage.open();
        await loginPage.loginAs('error_user', credentials.password);
        await inventoryPage.assertLoaded();

        await inventoryPage.addToCart('tta-bike-light');
        await inventoryPage.addToCart('tta-fleece-jacket');

        await expect(page.locator('[data-test="shopping-cart-badge"]')).toHaveText('2');
    });

    // FLAKY NETWORK: the inventory page takes 3 to 7 seconds to respond, but
    // LoginPage.loginAs() gives up after 5.
    test('login reaches the inventory page on a slow network', async ({ page, loginPage, inventoryPage }) => {
        const latencyMs = 3_000 + Math.random() * 4_000;
        await page.route('**/inventory.html', async (route) => {
            await new Promise((resolve) => setTimeout(resolve, latencyMs));
            await route.continue();
        });

        await loginPage.open();
        await loginPage.loginAs(credentials.standardUser, credentials.password);
        await inventoryPage.assertLoaded();
    });

    // FLAKY TEST DATA: the user comes from a shared pool. Sorting works for
    // standard_user and is broken for problem_user.
    test('a user from the shared pool sorts products by price', async ({ page, loginPage, inventoryPage }) => {
        const username = Math.random() < 0.5 ? 'standard_user' : 'problem_user';

        await loginPage.open();
        await loginPage.loginAs(username, credentials.password);
        await inventoryPage.assertLoaded();
        await page.locator('[data-test="product-sort-container"]').selectOption('lohi');

        await expect(
            page.locator('[data-test="inventory-item-price"]').first(),
            `cheapest product first for ${username}`,
        ).toHaveText('$7.99');
    });
});
