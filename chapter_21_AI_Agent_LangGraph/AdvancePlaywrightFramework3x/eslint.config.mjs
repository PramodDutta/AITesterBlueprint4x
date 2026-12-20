import parser from '@typescript-eslint/parser';
import playwright from 'eslint-plugin-playwright';

export default [
    // Keep the default directory scan on TypeScript source, including when reports exist.
    { ignores: ['*', '!src/', '**/*.{js,cjs,mjs}'] },
    {
        files: ['src/{api,fixtures,pages,tests,utils}/**/*.ts'],
        languageOptions: { parser },
        plugins: { playwright },
        rules: {
            'playwright/missing-playwright-await': ['error', { includePageLocatorMethods: true }],
            'playwright/valid-expect': 'error',
            'playwright/prefer-web-first-assertions': 'error',
            'playwright/no-unused-locators': 'error',
            'playwright/no-wait-for-timeout': 'error',
            'playwright/no-force-option': 'error',
            'playwright/no-page-pause': 'error',
        },
    },
    {
        files: ['src/tests/**/*.ts'],
        rules: {
            'playwright/no-focused-test': 'error',
            'playwright/no-skipped-test': ['error', { allowConditional: { skip: true }, disallowFixme: true }],
            'playwright/no-conditional-expect': 'error',
            'playwright/no-identical-title': 'error',
            'playwright/expect-expect': ['error', {
                assertFunctionNames: ['assertLoaded', 'assertOrderComplete', 'expectErrorContains'],
            }],
        },
    },
];
