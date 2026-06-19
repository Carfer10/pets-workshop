import { test, expect } from '@playwright/test';

test.describe('Tailspin Shelter Homepage', () => {
  test('should load homepage and display title', async ({ page }) => {
    await page.goto('/');

    await expect(page).toHaveTitle(/Tailspin Shelter - Find Your Forever Friend/);

    await expect(page.getByRole('heading', { name: 'Welcome to Tailspin Shelter' })).toBeVisible();

    await expect(page.getByText('Find your perfect companion from our wonderful selection')).toBeVisible();
  });

  test('should display dog list', async ({ page }) => {
    await page.goto('/');

    await expect(page.getByRole('heading', { name: 'Available Dogs' })).toBeVisible();

    const dogList = page.getByTestId('dog-list');
    await expect(dogList).toBeVisible();

    const dogCards = page.getByTestId('dog-card');
    await expect(dogCards).toHaveCount(6);
  });

  test('should display dog names and breeds', async ({ page }) => {
    await page.goto('/');

    await expect(page.getByTestId('dog-name').nth(0)).toHaveText('Buddy');
    await expect(page.getByTestId('dog-breed').nth(0)).toHaveText('Golden Retriever');

    await expect(page.getByTestId('dog-name').nth(1)).toHaveText('Luna');
    await expect(page.getByTestId('dog-breed').nth(1)).toHaveText('Husky');

    await expect(page.getByTestId('dog-name').nth(2)).toHaveText('Max');
    await expect(page.getByTestId('dog-breed').nth(2)).toHaveText('German Shepherd');
  });

  test('should display pagination controls', async ({ page }) => {
    await page.goto('/');

    const pagination = page.getByTestId('pagination');
    await expect(pagination).toBeVisible();
    await expect(page.getByTestId('pagination-info')).toContainText('Page 1 of 3');
    await expect(page.getByTestId('pagination-next')).toBeVisible();
  });

  test('should navigate to page 2', async ({ page }) => {
    await page.goto('/');

    await page.getByTestId('pagination-next').click();
    await expect(page).toHaveURL(/page=2/);

    const dogCards = page.getByTestId('dog-card');
    await expect(dogCards).toHaveCount(6);
    await expect(page.getByTestId('dog-name').nth(0)).toHaveText('Rocky');
  });

  // ------------------------------------------------------------------ //
  // FEAT-0002: Filtrar perros por raza — FD-06..FD-08                   //
  // ------------------------------------------------------------------ //

  test('FD-06: breed filter selector is visible and contains "Todas las razas"', async ({ page }) => {
    await page.goto('/');

    const breedFilter = page.getByTestId('breed-filter');
    await expect(breedFilter).toBeVisible();

    const allBreedsOption = breedFilter.locator('option[value=""]');
    await expect(allBreedsOption).toHaveText('Todas las razas');

    // At least one breed option beyond "Todas las razas"
    const options = breedFilter.locator('option');
    const count = await options.count();
    expect(count).toBeGreaterThan(1);
  });

  test('FD-07: selecting a breed updates URL with breed_id and shows only that breed', async ({ page }) => {
    await page.goto('/');

    const breedFilter = page.getByTestId('breed-filter');
    await expect(breedFilter).toBeVisible();

    await breedFilter.selectOption({ label: 'Golden Retriever' });
    await expect(page).toHaveURL(/breed_id=\d+/);

    // Selected option persists after reload
    await expect(breedFilter).not.toHaveValue('');

    // All visible dog-breed elements show "Golden Retriever"
    const dogBreeds = page.getByTestId('dog-breed');
    const count = await dogBreeds.count();
    expect(count).toBeGreaterThan(0);
    for (let i = 0; i < count; i++) {
      await expect(dogBreeds.nth(i)).toHaveText('Golden Retriever');
    }
  });

  test('FD-08: breed with no dogs shows localized empty-state message', async ({ page }) => {
    // Use a non-existent breed_id so the filtered list is empty and isFiltered=true
    await page.goto('/?breed_id=9999');

    await expect(page.getByTestId('dog-list')).not.toBeVisible();
    await expect(page.getByTestId('empty-state')).toBeVisible();
    await expect(page.getByTestId('empty-state')).toHaveText('No se encontraron perros con los criterios de búsqueda seleccionados.');
  });
});
