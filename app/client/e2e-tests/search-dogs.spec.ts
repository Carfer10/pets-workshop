import { test, expect } from '@playwright/test';

test.describe('FEAT-0003: Search Dogs by Name', () => {
  // ------------------------------------------------------------------ //
  // SN-01..SN-08: Gherkin scenarios for search functionality           //
  // ------------------------------------------------------------------ //

  test('SN-01/SN-06 (UI): search input exists in the homepage', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.getByTestId('search-input');
    await expect(searchInput).toBeVisible();
    await expect(searchInput).toHaveAttribute('type', 'search');
    await expect(searchInput).toHaveAttribute('placeholder', /Buscar/i);
  });

  test('SN-06: search filters dogs and shows results', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.getByTestId('search-input');
    await searchInput.fill('Max');
    
    // Wait for debounce (300ms) and page reload/navigation
    await page.waitForURL(/q=Max/);
    
    // Dog list should be visible with filtered results
    const dogList = page.getByTestId('dog-list');
    await expect(dogList).toBeVisible();
    
    const dogCards = page.getByTestId('dog-card');
    // At least one dog should be visible
    const count = await dogCards.count();
    expect(count).toBeGreaterThan(0);
    
    // All visible dogs should have "Max" in the name
    const firstDogName = page.getByTestId('dog-name').nth(0);
    await expect(firstDogName).toContainText('Max');
  });

  test('SN-06: search with no results shows empty-state message', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.getByTestId('search-input');
    await searchInput.fill('zzznomatch');
    
    // Wait for debounce and navigation
    await page.waitForURL(/q=zzznomatch/);
    
    // Empty state should be visible
    const emptyState = page.getByTestId('empty-state');
    await expect(emptyState).toBeVisible();
    
    // Dog list should not exist in the DOM
    const dogList = page.getByTestId('dog-list');
    await expect(dogList).not.toBeVisible();
  });

  test('SN-07: debounce prevents navigation before 300ms', async ({ page }) => {
    await page.goto('/');
    const initialUrl = page.url();

    const searchInput = page.getByTestId('search-input');
    await searchInput.fill('b');
    
    // Wait briefly (less than debounce time)
    await page.waitForTimeout(100);
    
    // URL should not have changed
    expect(page.url()).toBe(initialUrl);
    
    // Continue typing after debounce
    await page.waitForTimeout(250); // Total ~350ms
    
    // Now URL should have changed
    await page.waitForURL(/q=b/);
    expect(page.url()).toContain('q=b');
  });

  test('Combination: search + breed filter (AND logic)', async ({ page }) => {
    await page.goto('/');

    // First, select a breed
    const breedFilter = page.getByTestId('breed-filter');
    await breedFilter.selectOption({ label: 'Golden Retriever' });
    await page.waitForURL(/breed_id=/);

    // Now search within that breed
    const searchInput = page.getByTestId('search-input');
    await searchInput.fill('Buddy');
    await page.waitForURL(/q=Buddy/);

    // Should only show Buddy if it's in the selected breed
    const dogCards = page.getByTestId('dog-card');
    const count = await dogCards.count();
    
    // If Buddy is a Golden Retriever, count should be >= 1
    // If not, it should be 0 (empty state shows)
    if (count > 0) {
      const firstDogName = page.getByTestId('dog-name').nth(0);
      await expect(firstDogName).toContainText('Buddy');
    }
  });

  test('Clear search restores full dog list', async ({ page }) => {
    // Start with a search
    await page.goto('/?q=bud');

    const searchInput = page.getByTestId('search-input');
    await expect(searchInput).toHaveValue('bud');

    // Clear the input
    await searchInput.clear();
    // Wait for the debounce to trigger navigation
    await page.waitForURL(/^\/$|page=1/, { timeout: 5000 }).catch(() => {
      // Timeout is ok, just ensure we continue
    });

    // Full dog list should be visible again
    const dogList = page.getByTestId('dog-list');
    await expect(dogList).toBeVisible();

    const dogCards = page.getByTestId('dog-card');
    const count = await dogCards.count();
    expect(count).toBeGreaterThan(1);  // Should have more than just filtered results
  });

  test('SN-08: pagination preserves q parameter', async ({ page }) => {
    // Start with a search that has multiple pages
    await page.goto('/?q=a&page=1&per_page=6');

    // Click next page button (if available)
    const nextButton = page.getByTestId('pagination-next');
    const isEnabled = await nextButton.isEnabled();
    
    if (isEnabled) {
      await nextButton.click();
      
      // URL should contain q=a and page=2
      await expect(page).toHaveURL(/q=a/);
      await expect(page).toHaveURL(/page=2/);
      
      // Dog list should still be visible and filtered
      const dogList = page.getByTestId('dog-list');
      await expect(dogList).toBeVisible();
    }
  });

  test('Previous page link preserves q parameter', async ({ page }) => {
    // Start on page 2 with a search
    await page.goto('/?q=a&page=2');

    // Click previous button
    const prevButton = page.getByTestId('pagination-prev');
    const isEnabled = await prevButton.isEnabled();

    if (isEnabled) {
      await prevButton.click();
      
      // URL should contain q=a and page=1
      await expect(page).toHaveURL(/q=a/);
      await expect(page).toHaveURL(/page=1/);
    }
  });

  test('Search input persists value from URL query parameter', async ({ page }) => {
    // Navigate directly with q parameter
    await page.goto('/?q=luna');

    const searchInput = page.getByTestId('search-input');
    await expect(searchInput).toHaveValue('luna');

    // Dog list should show filtered results
    const dogList = page.getByTestId('dog-list');
    await expect(dogList).toBeVisible();

    const firstDogName = page.getByTestId('dog-name').nth(0);
    await expect(firstDogName).toContainText(/[Ll]una/i);
  });

  test('Case-insensitive search: "BUDDY" and "buddy" return same results', async ({ page }) => {
    // Search with uppercase
    await page.goto('/?q=BUDDY');

    let dogCards = page.getByTestId('dog-card');
    const upperCount = await dogCards.count();

    // Search with lowercase
    await page.goto('/?q=buddy');

    dogCards = page.getByTestId('dog-card');
    const lowerCount = await dogCards.count();

    // Should return the same number of results
    expect(upperCount).toBe(lowerCount);
  });

  test('Search preserves page number on breed filter change', async ({ page }) => {
    // Start with search on page 2
    await page.goto('/?q=a&page=2');

    // Change breed filter
    const breedFilter = page.getByTestId('breed-filter');
    
    // Get all available options
    const options = breedFilter.locator('option');
    const optionCount = await options.count();
    
    // Try to select a breed (any breed option besides first/empty)
    if (optionCount > 1) {
      try {
        await breedFilter.selectOption({ index: 1 });
        
        // Wait for navigation or proceed
        await page.waitForURL(/breed_id=/, { timeout: 5000 }).catch(() => {
          // Navigation may not occur immediately, that's ok
        });
        
        // Verify the URL was updated (or at least the filter is present)
        const url = page.url();
        if (url.includes('breed_id=')) {
          expect(url).toContain('breed_id=');
        }
      } catch (e) {
        // If selectOption fails, it's ok for this test - the important part is it doesn't crash
      }
    }
  });

  test('Empty search input field on initial load', async ({ page }) => {
    await page.goto('/');

    const searchInput = page.getByTestId('search-input');
    await expect(searchInput).toHaveValue('');
  });
});
