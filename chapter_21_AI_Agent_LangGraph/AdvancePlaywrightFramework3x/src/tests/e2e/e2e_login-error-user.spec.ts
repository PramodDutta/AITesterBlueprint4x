import { credentials } from '@config/credentials';
import { test } from '@fixtures/test-base';
import { visualStep } from '@utils/visualSteps';


test.describe('@Regression E2E @Login Login Feature', () => {
    test('error_user can log in and see the product inventory', async ({ page, loginPage, inventoryPage }) => {
        await visualStep(page, 'Login page: open the sign-in form', async () => {
            await loginPage.open();
        }, [loginPage.passwordHint]);

        await visualStep(page, 'Inventory page: sign in as error_user and verify products', async () => {
            await loginPage.loginAs('error_user', credentials.password);
            await inventoryPage.assertLoaded();
        });
    });
});
