import { test, expect } from '@playwright/test'

// The contact form was a WordPress feature. This checks its replacement in
// public/ffc-mail-forms.js.
test('contact form asks for what is missing, then hands over a filled-in email', async ({
  page,
  context,
  baseURL,
}) => {
  const url = new URL(baseURL || 'http://localhost:3000').origin
  await context.addCookies([{ name: 'cookie-consent', value: 'declined', url }])
  await page.goto('/contact-us/')
  const form = page.locator('#wpforms-form-89')
  const send = form.getByRole('button', { name: 'Submit' })
  await send.click()
  await expect(form.getByText('This is a required field.')).toHaveCount(3)

  await form.getByLabel('First').fill('Ana')
  await form.getByLabel('Last').fill('Test')
  await form.getByLabel('Email').fill('not an address')
  await form.getByLabel('Comment or Message').fill('Hello')
  await send.click()
  await expect(form.getByText('Please enter a valid email address!')).toHaveCount(1)
  await form.getByLabel('Email').fill('ana@example.org')
  await send.click()
  await expect(page.getByRole('status')).toContainText('adwebb@nochaos.org')
})
