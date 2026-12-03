// Inspect the browser navigation to the cited school URL independently of Mock data.
async (page) => {
  const response = await page.goto('https://www.fzu.edu.cn/', { waitUntil: 'domcontentloaded', timeout: 30000 });
  return { url: page.url(), httpStatus: response?.status(), title: await page.title() };
}
